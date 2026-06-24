import { useState, useRef } from 'react'
import './App.css'

// Pip positions (1-9) for each die value on a 3×3 grid:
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

function Die({ value, rolling }) {
  const active = PIPS[value] || []
  return (
    <div className={`die${rolling ? ' rolling' : ''}`}>
      {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((pos) => (
        <div key={pos} className={`pip${active.includes(pos) ? ' active' : ''}`} />
      ))}
    </div>
  )
}

function DiceSection() {
  const [values, setValues] = useState([1, 1])
  const [rolling, setRolling] = useState(false)
  const [hasRolled, setHasRolled] = useState(false)
  const timerRef = useRef(null)

  function roll() {
    if (rolling) return
    setRolling(true)
    setHasRolled(true)
    const final = [rnd(), rnd()]

    timerRef.current = setInterval(() => {
      setValues([rnd(), rnd()])
    }, 80)

    setTimeout(() => {
      clearInterval(timerRef.current)
      setValues(final)
      setRolling(false)
    }, 1400)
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
          <h3>
            {data.city}, {data.country}
          </h3>
          <p className="temp">
            {data.temp_c}°C{' '}
            <span>/ {data.temp_f}°F</span>
          </p>
          <p className="desc">{data.description}</p>
          <p className="feels">Feels like {data.feels_like_c}°C</p>
        </div>
      )}
    </section>
  )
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
