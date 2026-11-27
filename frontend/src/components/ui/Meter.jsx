import './Meter.css'

function Meter({ value, max = 100 }) {
  const percent = Math.min(Math.max((value / max) * 100, 0), 100)

  return (
    <div className="meter" aria-hidden="true">
      <div className="meter-fill" style={{ width: `${percent}%` }} />
    </div>
  )
}

export default Meter
