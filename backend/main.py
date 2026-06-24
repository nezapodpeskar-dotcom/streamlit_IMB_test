"""
FastAPI backend — used for local development and VPS deployment.
Run: uvicorn main:app --reload
The Vite dev server proxies /api/* here automatically (vite.config.js).
Uses Open-Meteo (open-meteo.com) — free, no API key required.
"""
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="MadaAgain API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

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


async def geocode(client: httpx.AsyncClient, city: str):
    resp = await client.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
    )
    data = resp.json()
    results = data.get("results")
    if not results:
        raise HTTPException(404, detail=f'City "{city}" not found')
    r = results[0]
    return r["latitude"], r["longitude"], r["name"], r.get("country_code", "")


@app.get("/api/weather")
async def weather(city: str):
    async with httpx.AsyncClient(timeout=8) as client:
        lat, lon, name, country = await geocode(client, city)
        resp = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code",
                "wind_speed_unit": "ms",
            },
        )

    if resp.status_code != 200:
        raise HTTPException(502, detail="Weather service error")

    cur = resp.json()["current"]
    temp_c = round(cur["temperature_2m"], 1)
    feels_c = round(cur["apparent_temperature"], 1)
    code = cur.get("weather_code", 0)
    return {
        "city": name,
        "country": country.upper(),
        "temp_c": temp_c,
        "temp_f": round(temp_c * 9 / 5 + 32, 1),
        "feels_like_c": feels_c,
        "description": WMO_DESCRIPTIONS.get(code, "unknown"),
    }
