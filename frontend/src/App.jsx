
import { useState } from 'react'
import './App.css'

function App() {
  const [origin, setOrigin] = useState('')
  const [destination, setDestination] = useState('')
  const [departureDate, setDepartureDate] = useState('')
  const [passengers, setPassengers] = useState(1)
  const [flights, setFlights] = useState([])

  async function handleSearch(event) {
    event.preventDefault()

    try {
      const response = await fetch('http://127.0.0.1:8000/search-flights', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          origin,
          destination,
          departure_date: departureDate,
          passengers
        })
      })

      const data = await response.json()

      console.log('Status:', response.status)
      console.log('Full backend response:', data)

      if (!response.ok) {
        throw new Error(data.detail || 'Flight search failed')
      }

      const results = data.debug_response

if (Array.isArray(results)) {
  const parsedFlights = results.map((flight) => JSON.parse(flight))
  setFlights(parsedFlights)
} else {
  console.error('Unexpected response structure:', data)
  setFlights([])
}

    } catch (error) {
      console.error('Error:', error)
      alert(error.message)
    }
  }

  return (
    <div>
      <h1>Flight Search</h1>
      <p>Find your next flight.</p>

      <form onSubmit={handleSearch}>
        <label>From</label>
        <input
          type="text"
          placeholder="e.g. AMM"
          value={origin}
          onChange={(event) => setOrigin(event.target.value)}
          required
        />

        <label>To</label>
        <input
          type="text"
          placeholder="e.g. LHR"
          value={destination}
          onChange={(event) => setDestination(event.target.value)}
          required
        />

        <label>Departure Date</label>
        <input
          type="date"
          value={departureDate}
          onChange={(event) => setDepartureDate(event.target.value)}
          required
        />

        <label>Passengers</label>
        <input
          type="number"
          min="1"
          value={passengers}
          onChange={(event) => setPassengers(Number(event.target.value))}
        />

        <button type="submit">Search Flights</button>
      </form>

      <div>
        <h2>Flight Results</h2>

        {flights.length === 0 ? (
          <p>No flights to display yet.</p>
        ) : (
          flights.map((flight, index) => (
  <div className="flight-card" key={index}>
    <h3>{flight.airline}</h3>

    <p className="flight-price">
      {flight.price} {flight.currency}
    </p>

    <p className="flight-details">
      Duration: {flight.duration
        .replace('PT', '')
        .replace('H', 'h ')
        .replace('M', 'm')}
    </p>

    <p className="flight-details">
      {flight.stops === 0 ? 'Direct flight' : `${flight.stops} stop(s)`}
    </p>
  </div>
))
        )}
      </div>
    </div>
  )
}

export default App
