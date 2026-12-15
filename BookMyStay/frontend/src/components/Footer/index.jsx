import { Link } from 'react-router-dom'

export default function Footer() {
  return <footer className="site-footer"><div className="shell footer-inner"><Link className="brand" to="/">BookMyStay</Link><Link to="/rooms">Explore stays</Link></div></footer>
}
