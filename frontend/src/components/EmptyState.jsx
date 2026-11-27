import './EmptyState.css'

function EmptyState({ icon: Icon, title, description, children }) {
  return (
    <section className="empty-state">
      {Icon && (
        <span className="empty-state-icon">
          <Icon size={22} aria-hidden="true" />
        </span>
      )}
      <h2 className="empty-state-title">{title}</h2>
      {description && <p className="empty-state-description">{description}</p>}
      {children}
    </section>
  )
}

export default EmptyState
