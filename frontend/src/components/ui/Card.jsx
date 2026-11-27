import './Card.css'

function Card({ eyebrow, title, action, className, children }) {
  const classes = ['card', className].filter(Boolean).join(' ')

  return (
    <section className={classes}>
      {(title || action) && (
        <header className="card-header">
          <div>
            {eyebrow && <p className="card-eyebrow">{eyebrow}</p>}
            {title && <h2 className="card-title">{title}</h2>}
          </div>
          {action}
        </header>
      )}
      {children}
    </section>
  )
}

export default Card
