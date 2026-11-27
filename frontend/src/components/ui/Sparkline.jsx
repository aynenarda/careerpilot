import { useState } from 'react'
import './Sparkline.css'

const WIDTH = 240
const HEIGHT = 56
const PADDING = 6
const HIT_WIDTH = 24

function Sparkline({ label, points }) {
  const [activeIndex, setActiveIndex] = useState(null)

  if (points.length < 2) {
    return null
  }

  const values = points.map((point) => point.value)
  const min = Math.min(...values)
  const max = Math.max(...values)
  const lastIndex = points.length - 1

  const x = (index) => PADDING + (index * (WIDTH - PADDING * 2)) / lastIndex
  const y = (value) =>
    max === min ? HEIGHT / 2 : PADDING + ((max - value) * (HEIGHT - PADDING * 2)) / (max - min)

  const line = points.map((point, index) => `${x(index)},${y(point.value)}`).join(' ')
  const active = activeIndex === null ? null : points[activeIndex]

  function handleKeyDown(event) {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') {
      return
    }
    event.preventDefault()
    const step = event.key === 'ArrowLeft' ? -1 : 1
    setActiveIndex((index) => Math.min(Math.max((index ?? lastIndex) + step, 0), lastIndex))
  }

  return (
    <div className="sparkline">
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        width={WIDTH}
        height={HEIGHT}
        role="img"
        aria-label={label}
        tabIndex={0}
        onFocus={() => setActiveIndex(lastIndex)}
        onBlur={() => setActiveIndex(null)}
        onKeyDown={handleKeyDown}
        onPointerLeave={() => setActiveIndex(null)}
      >
        <polyline className="sparkline-line" points={line} />
        {active && activeIndex !== lastIndex && (
          <circle className="sparkline-dot" cx={x(activeIndex)} cy={y(active.value)} r="4" />
        )}
        <circle className="sparkline-dot is-current" cx={x(lastIndex)} cy={y(values[lastIndex])} r="4" />
        {points.map((point, index) => (
          <rect
            key={point.label}
            className="sparkline-hit"
            x={x(index) - HIT_WIDTH / 2}
            y="0"
            width={HIT_WIDTH}
            height={HEIGHT}
            onPointerEnter={() => setActiveIndex(index)}
          />
        ))}
      </svg>

      {active && (
        <div
          className="sparkline-tooltip"
          style={{ left: `${(x(activeIndex) / WIDTH) * 100}%` }}
          aria-hidden="true"
        >
          <strong>{active.value}</strong>
          <span>{active.label}</span>
        </div>
      )}

      <table className="sr-only">
        <caption>{label}</caption>
        <tbody>
          {points.map((point) => (
            <tr key={point.label}>
              <th scope="row">{point.label}</th>
              <td>{point.value}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default Sparkline
