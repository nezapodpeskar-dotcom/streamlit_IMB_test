"""
Vercel serverless function — no external dependencies (stdlib only).
Uses Open-Meteo (open-meteo.com) — free, no API key required.
Reachable at: /api/weather?city=London
"""
from http.server import BaseHTTPRequestHandler
import urllib.request
import urllib.parse
import json

WMO_DESCRIPTIONS = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "foggy", 48: "depositing rime fog",
    51: "light drizzle", 53: "moderate drizzle", 55: "dense drizzle",
    61: "slight rain", 63: "moderate rain", 65: "heavy rain",
    71: "slight snow", 73: "moderate snow", 75: "heavy snow", 77: "snow grains",
    80: "slight showers", 81: "moderate showers", 82: "violent showers",
    85: "slight snow showers", 86: "heavy snow showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "thunderstorm with heavy hail",
}


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=8) as r:
        return json.loads(r.read())


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        city = params.get("city", [""])[0].strip()

        if not city:
            self._respond(400, {"error": "city query parameter is required"})
            return

        try:
            geo_url = (
                "https://geocoding-api.open-meteo.com/v1/search?"
                + urllib.parse.urlencode({"name": city, "count": 1, "language": "en", "format": "json"})
            )
            geo = fetch(geo_url)
            results = geo.get("results")
            if not results:
                self._respond(404, {"error": f'City "{city}" not found'})
                return

            r = results[0]
            lat, lon = r["latitude"], r["longitude"]
            name = r["name"]
            country = r.get("country_code", "").upper()

            wx_url = (
                "https://api.open-meteo.com/v1/forecast?"
                + urllib.parse.urlencode({
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code",
                })
            )
            wx = fetch(wx_url)
            cur = wx["current"]
            temp_c = round(cur["temperature_2m"], 1)
            feels_c = round(cur["apparent_temperature"], 1)
            code = cur.get("weather_code", 0)

            self._respond(200, {
                "city": name,
                "country": country,
                "temp_c": temp_c,
                "temp_f": round(temp_c * 9 / 5 + 32, 1),
                "feels_like_c": feels_c,
                "description": WMO_DESCRIPTIONS.get(code, "unknown"),
            })
        except Exception as exc:
            self._respond(502, {"error": str(exc)})

    def _respond(self, code: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_):
        pass
