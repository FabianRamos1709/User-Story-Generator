import React, { useState, useEffect } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { Wand2, LayoutList, FolderOpen, LogOut, CheckCircle, XCircle, Cpu } from 'lucide-react'
import api from '../api/client'

const nav = [
  { to: '/',          icon: Wand2,       label: 'Generar HU'   },
  { to: '/proyectos', icon: FolderOpen,  label: 'Proyectos'    },
  { to: '/historias', icon: LayoutList,  label: 'Mis historias'},
]

export default function Layout({ session, onLogout, children }) {
  const [ollama, setOllama] = useState(null)

  useEffect(() => {
    api.get('/auth/ollama-status')
      .then(r => setOllama(r.data.activo))
      .catch(() => setOllama(false))
  }, [])

  const initials = session.full_name
    ?.split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase() || 'U'

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Sidebar */}
      <aside style={{
        width: '220px', minWidth: '220px',
        background: 'var(--surface)', borderRight: '0.5px solid var(--border)',
        display: 'flex', flexDirection: 'column', padding: '1.25rem 0'
      }}>
        {/* Logo */}
        <div style={{
          display: 'flex', alignItems: 'center', gap: '10px',
          padding: '0 1.25rem 1.25rem',
          borderBottom: '0.5px solid var(--border)'
        }}>
          <div style={{
            width: '32px', height: '32px', borderRadius: 'var(--radius)',
            background: 'var(--purple-light)', display: 'flex',
            alignItems: 'center', justifyContent: 'center'
          }}>
            <Wand2 size={16} color="var(--purple)" />
          </div>
          <div>
            <div style={{ fontSize: '13px', fontWeight: '600' }}>HU Generator</div>
            <div style={{ fontSize: '11px', color: 'var(--text3)' }}>for Taiga</div>
          </div>
        </div>

        {/* Nav */}
        <nav style={{ padding: '1rem 0.75rem', flex: 1 }}>
          <div style={{ fontSize: '10px', fontWeight: '600', color: 'var(--text3)', letterSpacing: '0.08em', textTransform: 'uppercase', padding: '0 0.5rem 0.5rem' }}>
            Principal
          </div>
          {nav.map(({ to, icon: Icon, label }) => (
            <NavLink key={to} to={to} end={to === '/'} style={({ isActive }) => ({
              display: 'flex', alignItems: 'center', gap: '9px',
              padding: '8px 10px', borderRadius: 'var(--radius)',
              fontSize: '13px', fontWeight: isActive ? '500' : '400',
              color: isActive ? 'var(--purple)' : 'var(--text2)',
              background: isActive ? 'var(--purple-light)' : 'transparent',
              textDecoration: 'none', marginBottom: '2px'
            })}>
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Ollama status */}
        <div style={{ padding: '0 0.75rem', marginBottom: '0.75rem' }}>
          <div style={{
            display: 'flex', alignItems: 'center', gap: '8px',
            padding: '8px 10px', borderRadius: 'var(--radius)',
            background: 'var(--surface2)', fontSize: '12px'
          }}>
            <Cpu size={14} color="var(--text3)" />
            <span style={{ color: 'var(--text2)', flex: 1 }}>Ollama</span>
            {ollama === null ? (
              <span style={{ color: 'var(--text3)' }}>...</span>
            ) : ollama ? (
              <CheckCircle size={13} color="var(--teal)" />
            ) : (
              <XCircle size={13} color="var(--red)" />
            )}
          </div>
        </div>

        {/* User */}
        <div style={{
          margin: '0 0.75rem',
          padding: '10px', border: '0.5px solid var(--border)',
          borderRadius: 'var(--radius)', display: 'flex',
          alignItems: 'center', gap: '8px'
        }}>
          <div style={{
            width: '28px', height: '28px', borderRadius: '50%',
            background: 'var(--teal-light)', display: 'flex',
            alignItems: 'center', justifyContent: 'center',
            fontSize: '11px', fontWeight: '600', color: 'var(--teal)', flexShrink: 0
          }}>
            {initials}
          </div>
          <div style={{ flex: 1, overflow: 'hidden' }}>
            <div style={{ fontSize: '12px', fontWeight: '500', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {session.full_name}
            </div>
            <div style={{ fontSize: '10px', color: 'var(--text3)' }}>taiga.io · conectado</div>
          </div>
          <button onClick={onLogout} title="Cerrar sesión" style={{
            background: 'none', border: 'none', color: 'var(--text3)',
            cursor: 'pointer', display: 'flex', alignItems: 'center', flexShrink: 0
          }}>
            <LogOut size={14} />
          </button>
        </div>
      </aside>

      {/* Main */}
      <main style={{ flex: 1, overflow: 'auto', display: 'flex', flexDirection: 'column' }}>
        {children}
      </main>
    </div>
  )
}
