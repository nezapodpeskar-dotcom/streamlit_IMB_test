import { useState } from 'react'
import './App.css'

// Pip positions (1-9) for each face value on a 3×3 grid:
//  1 2 3
//  4 5 6
//  7 8 9
const PIPS = {
  1: [5],
  2: [3, 7],
  3: [3, 5, 7],
  4: [1, 3, 7, 9],
  5: [1, 3, 5, 7, 9],
  6: [1, 3, 4, 6, 7, 9],
}

// Cube rotation to bring each face value to the front
const FACE_ROTATION = {
  1: 'rotateX(0deg)   rotateY(0deg)',
  2: 'rotateX(0deg)   rotateY(-90deg)',
  3: 'rotateX(90deg)  rotateY(0deg)',
  4: 'rotateX(-90deg) rotateY(0deg)',
  5: 'rotateX(0deg)   rotateY(90deg)',
  6: 'rotateX(0deg)   rotateY(180deg)',
}

function Face({ value }) {
  const active = PIPS[value] || []
  return (
    <>
      {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((pos) => (
        <div key={pos} className={`pip${active.includes(pos) ? ' active' : ''}`} />
      ))}
    </>
  )
}

function Die({ value, rolling }) {
  return (
    <div className="die-scene">
      {/* die-tilt holds a fixed corner angle so top + right faces stay visible */}
      <div className="die-tilt">
        <div
          className={`die-cube${rolling ? ' rolling' : ''}`}
          style={rolling ? undefined : { transform: FACE_ROTATION[value] }}
        >
          {/* Standard dice layout: opposite faces sum to 7 */}
          <div className="face face-front"><Face value={1} /></div>
          <div className="face face-back"><Face value={6} /></div>
          <div className="face face-right"><Face value={2} /></div>
          <div className="face face-left"><Face value={5} /></div>
          <div className="face face-top"><Face value={3} /></div>
          <div className="face face-bottom"><Face value={4} /></div>
        </div>
      </div>
    </div>
  )
}

function DiceSection() {
  const [values, setValues] = useState([1, 1])
  const [rolling, setRolling] = useState(false)
  const [hasRolled, setHasRolled] = useState(false)

  function roll() {
    if (rolling) return
    setValues([rnd(), rnd()])
    setRolling(true)
    setHasRolled(true)
    setTimeout(() => setRolling(false), 1500)
  }

  return (
    <section className="card">
      <h2>Dice</h2>
      <div className="dice-row">
        <Die value={values[0]} rolling={rolling} />
        <Die value={values[1]} rolling={rolling} />
      </div>

      {hasRolled && !rolling && (
        <p className="result">
          {values[0]} + {values[1]} ={' '}
          <strong>{values[0] + values[1]}</strong>
        </p>
      )}

      <button className="btn" onClick={roll} disabled={rolling}>
        {rolling ? 'Rolling…' : hasRolled ? 'Roll Again' : 'Roll Dice'}
      </button>
    </section>
  )
}

function WeatherSection() {
  const [city, setCity] = useState('')
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function fetchWeather() {
    const q = city.trim()
    if (!q) return
    setLoading(true)
    setError('')
    setData(null)
    try {
      const res = await fetch(`/api/weather?city=${encodeURIComponent(q)}`)
      const json = await res.json()
      if (!res.ok) throw new Error(json.error || json.detail || 'City not found')
      setData(json)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card">
      <h2>Weather</h2>
      <div className="weather-input">
        <input
          type="text"
          placeholder="City name…"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && fetchWeather()}
        />
        <button className="btn" onClick={fetchWeather} disabled={loading}>
          {loading ? 'Fetching…' : 'Get Temperature'}
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      {data && (
        <div className="weather-result">
          <h3>{data.city}, {data.country}</h3>
          <p className="temp">
            <span className="weather-emoji">{weatherEmoji(data.description)}</span>
            {data.temp_c}°C <span>/ {data.temp_f}°F</span>
          </p>
          <p className="desc">{data.description}</p>
          <p className="feels">Feels like {data.feels_like_c}°C</p>
        </div>
      )}
    </section>
  )
}

function weatherEmoji(description) {
  const d = description.toLowerCase()
  if (d.includes('thunderstorm'))                          return '⛈'
  if (d.includes('snow') || d.includes('sleet'))          return '❄️'
  if (d.includes('shower') || d.includes('drizzle'))      return '🌦'
  if (d.includes('rain'))                                  return '🌧'
  if (d.includes('fog') || d.includes('mist') || d.includes('haze') || d.includes('rime')) return '🌫'
  if (d.includes('overcast'))                              return '☁️'
  if (d.includes('partly cloudy') || d.includes('scattered')) return '⛅'
  if (d.includes('mainly clear') || d.includes('few clouds')) return '🌤'
  if (d.includes('clear'))                                 return '☀️'
  return '🌡️'
}

function rnd() {
  return Math.ceil(Math.random() * 6)
}

export default function App() {
  return (
    <div className="app">
      <header>
        <h1>MadaAgain</h1>
        <p>Dice &amp; Weather Demo</p>
      </header>
      <main>
        <DiceSection />
        <WeatherSection />
      </main>
    </div>
  )
}
