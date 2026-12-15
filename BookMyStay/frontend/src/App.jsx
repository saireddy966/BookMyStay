import { Link, Route, Routes } from 'react-router-dom'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import ProtectedRoute from './components/ProtectedRoute'
import Home from './pages/Home'
import Login from './pages/Login'
import { ForgotPassword, ResetPassword } from './pages/PasswordReset'
import Register from './pages/Register'
import Rooms from './pages/Rooms'
import RoomDetails from './pages/RoomDetails'
import Cart from './pages/Cart'
import Checkout from './pages/Checkout'
import MyOrders from './pages/MyOrders'
import HostDashboard from './pages/HostDashboard'
import ManageRooms, { AddStay } from './pages/ManageRooms'
import HostOrders from './pages/HostOrders'

export default function App() {
  return <>
    <Navbar />
    <main className="shell">
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/rooms" element={<Rooms />} />
        <Route path="/rooms/:id" element={<RoomDetails />} />
        <Route path="/login" element={<Login />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="/register" element={<Register />} />
        <Route element={<ProtectedRoute role="guest" />}>
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<Checkout />} />
          <Route path="/orders" element={<MyOrders key="list" />} />
          <Route path="/orders/:id" element={<MyOrders key="detail" />} />
        </Route>
        <Route element={<ProtectedRoute role="host" />}>
          <Route path="/host" element={<HostDashboard />} />
          <Route path="/host/rooms" element={<ManageRooms />} />
          <Route path="/host/rooms/new" element={<AddStay />} />
          <Route path="/host/orders" element={<HostOrders />} />
        </Route>
        <Route path="*" element={<section className="section"><h1>Page unavailable</h1><Link className="text-link" to="/">Back to home</Link></section>} />
      </Routes>
    </main>
    <Footer />
  </>
}
