import React, { useState } from 'react'
import { Wand2, Eye, EyeOff } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../api/client'

const s = {
  page: {
    minHeight: '100vh', display: 'flex', alignItems: 'center',
    justifyContent: 'center', background: 'var(--bg)', padding: '1rem'
  },
  box: {
    background: 'var(--surface)', border: '0.5px solid var(--border)',
    borderRadius: 'var(--radius-lg)', padding: '2rem', width: '100%',
    maxWidth: '380px'
  },
  logo: {
    display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '1.75rem'
  },
  logoIcon: {
    width: '36px', height: '36px', borderRadius: 'var(--radius)',
    background: 'var(--purple-light)', display: 'flex',
    alignItems: 'center', justifyContent: 'center'
  },
  title: { fontSize: '18px', fontWeight: '600', color: 'var(--text)' },
  sub:   { fontSize: '12px', color: 'var(--text3)', marginTop: '1px' },
  label: { fontSize: '12px', color: 'var(--text2)', marginBottom: '5px', display: 'block' },
  input: {
    width: '100%', padding: '9px 12px', border: '0.5px solid var(--border2)',
    borderRadius: 'var(--radius)', background: 'var(--surface)',
    color: 'var(--text)', fontSize: '13px', outline: 'none'
  },
  passWrap: { position: 'relative' },
  eye: {
    position: 'absolute', right: '10px', top: '50%', transform: 'translateY(-50%)',
    background: 'none', border: 'none', color: 'var(--text3)', cursor: 'pointer',
    display: 'flex', alignItems: 'center'
  },
  group: { marginBottom: '1rem' },
  btn: {
    width: '100%', padding: '10px', background: 'var(--purple)',
    color: '#fff', border: 'none', borderRadius: 'var(--radius)',
    fontSize: '14px', fontWeight: '500', marginTop: '0.5rem',
    display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px'
  }
}

export default function Login({ onLogin }) {
  const [form, setForm]     = useState({ username: '', password: '' })
  const [show, setShow]     = useState(false)
  const [loading, setLoading] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await api.post('/auth/login', form)
      toast.success(`Bienvenido, ${data.full_name}`)
      onLogin(data)
    } catch {
      toast.error('Credenciales inválidas')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={s.page}>
      <div style={s.box}>
        <div style={s.logo}>
          <div style={s.logoIcon}>
            <Wand2 size={18} color="var(--purple)" />
          </div>
          <div>
            <div style={s.title}>HU Generator</div>
            <div style={s.sub}>Conecta con Taiga</div>
          </div>
        </div>

        <form onSubmit={submit}>
          <div style={s.group}>
            <label style={s.label}>Usuario o email</label>
            <input
              style={s.input} required
              value={form.username}
              onChange={e => setForm(f => ({ ...f, username: e.target.value }))}
              placeholder="tu@email.com"
            />
          </div>

          <div style={s.group}>
            <label style={s.label}>Contraseña</label>
            <div style={s.passWrap}>
              <input
                style={{ ...s.input, paddingRight: '36px' }}
                type={show ? 'text' : 'password'}
                required
                value={form.password}
                onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                placeholder="••••••••"
              />
              <button type="button" style={s.eye} onClick={() => setShow(v => !v)}>
                {show ? <EyeOff size={15} /> : <Eye size={15} />}
              </button>
            </div>
          </div>

          <button style={s.btn} disabled={loading}>
            {loading ? 'Conectando...' : <><Wand2 size={15} /> Iniciar sesión</>}
          </button>
        </form>
      </div>
    </div>
  )
}
