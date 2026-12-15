import { heroPhoto } from '../../assets/photos'

export default function AuthLayout({ title, children }) {
  return <section className="auth-layout">
    <img className="auth-photo" src={heroPhoto} alt="" />
    <div className="auth-content">
      <h1>{title}</h1>
      {children}
    </div>
  </section>
}
