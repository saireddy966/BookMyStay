export function Notice({ children }) {
  return children ? <p role="alert" className="notice">{children}</p> : null
}

export default function Loader() {
  return <p className="loader" role="status">Loading...</p>
}
