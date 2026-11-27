import { Link } from 'react-router-dom'
import './Button.css'

function Button({ to, variant = 'secondary', className, children, ...props }) {
  const classes = ['button', `button-${variant}`, className].filter(Boolean).join(' ')

  if (to) {
    return (
      <Link to={to} className={classes} {...props}>
        {children}
      </Link>
    )
  }

  return (
    <button type="button" className={classes} {...props}>
      {children}
    </button>
  )
}

export default Button
