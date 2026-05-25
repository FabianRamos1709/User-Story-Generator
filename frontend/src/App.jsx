import React, { useState, useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Login from './pages/Login'
import Layout from './components/Layout'
import Generar from './pages/Generar'
import Proyectos from './pages/Proyectos'
import Historias from './pages/Historias'

export default function App() {
  const [session, setSession] = useState(() =>
    JSON.parse(localStorage.getItem('session') || 'null')
  )

  const handleLogin = (data) => {
    localStorage.setItem('session', JSON.stringify(data))
    setSession(data)
  }

  const handleLogout = () => {
    localStorage.removeItem('session')
    setSession(null)
  }

  if (!session) return <Login onLogin={handleLogin} />

  return (
    <Layout session={session} onLogout={handleLogout}>
      <Routes>
        <Route path="/"           element={<Generar session={session} />} />
        <Route path="/proyectos"  element={<Proyectos session={session} />} />
        <Route path="/historias"  element={<Historias session={session} />} />
        <Route path="*"           element={<Navigate to="/" />} />
      </Routes>
    </Layout>
  )
}
