import React, { useState, useEffect } from 'react'
import { FolderOpen, Plus, Check } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../api/client'

const s = {
  page: { display: 'flex', flexDirection: 'column', height: '100%' },
  topbar: {
    padding: '1rem 1.5rem', background: 'var(--surface)',
    borderBottom: '0.5px solid var(--border)',
    display: 'flex', alignItems: 'center', justifyContent: 'space-between'
  },
  title: { fontSize: '16px', fontWeight: '600' },
  sub:   { fontSize: '12px', color: 'var(--text3)', marginTop: '1px' },
  body:  { flex: 1, overflow: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' },
  card:  {
    background: 'var(--surface)', border: '0.5px solid var(--border)',
    borderRadius: 'var(--radius-lg)', padding: '1.25rem'
  },
  cardTitle: { fontSize: '13px', fontWeight: '500', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' },
  label: { fontSize: '12px', color: 'var(--text2)', marginBottom: '5px', display: 'block' },
  input: {
    width: '100%', padding: '8px 10px', border: '0.5px solid var(--border2)',
    borderRadius: 'var(--radius)', background: 'var(--surface)',
    color: 'var(--text)', fontSize: '13px', outline: 'none', marginBottom: '10px'
  },
  btn: {
    display: 'inline-flex', alignItems: 'center', gap: '6px',
    padding: '8px 14px', borderRadius: 'var(--radius)',
    fontSize: '13px', fontWeight: '500', border: 'none',
    background: 'var(--purple)', color: '#fff', cursor: 'pointer'
  },
  grid: { display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', gap: '10px' },
  pcard: {
    border: '0.5px solid var(--border)', borderRadius: 'var(--radius)',
    padding: '12px 14px', display: 'flex', alignItems: 'center', gap: '10px'
  },
  picon: {
    width: '32px', height: '32px', borderRadius: 'var(--radius)',
    background: 'var(--purple-light)', display: 'flex',
    alignItems: 'center', justifyContent: 'center', flexShrink: 0
  }
}

export default function Proyectos({ session }) {
  const [proyectos, setProyectos] = useState([])
  const [form, setForm] = useState({ nombre: '', descripcion: '', tipo: '1' })
  const [loading, setLoading] = useState(false)

  const cargar = () => {
    api.get('/proyectos/', { headers: { 'user-id': session.user_id } })
      .then(r => setProyectos(r.data))
      .catch(() => toast.error('Error al cargar proyectos'))
  }

  useEffect(() => { cargar() }, [])

  const crear = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await api.post('/proyectos/', {
        nombre: form.nombre, descripcion: form.descripcion, es_scrum: form.tipo === '1'
      })
      toast.success('Proyecto creado')
      setForm({ nombre: '', descripcion: '', tipo: '1' })
      cargar()
    } catch {
      toast.error('Error al crear proyecto')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={s.page}>
      <div style={s.topbar}>
        <div>
          <div style={s.title}>Proyectos</div>
          <div style={s.sub}>{proyectos.length} proyectos en Taiga</div>
        </div>
      </div>
      <div style={s.body}>
        {/* Crear */}
        <div style={s.card}>
          <div style={s.cardTitle}><Plus size={15} /> Crear nuevo proyecto</div>
          <form onSubmit={crear}>
            <label style={s.label}>Nombre</label>
            <input style={s.input} required value={form.nombre}
              onChange={e => setForm(f => ({ ...f, nombre: e.target.value }))}
              placeholder="Mi nuevo proyecto" />
            <label style={s.label}>Descripción</label>
            <input style={s.input} value={form.descripcion}
              onChange={e => setForm(f => ({ ...f, descripcion: e.target.value }))}
              placeholder="Descripción del proyecto" />
            <label style={s.label}>Tipo</label>
            <select style={s.input} value={form.tipo} onChange={e => setForm(f => ({ ...f, tipo: e.target.value }))}>
              <option value="1">Scrum</option>
              <option value="2">Kanban</option>
            </select>
            <button style={s.btn} disabled={loading}>
              <Plus size={14} /> {loading ? 'Creando...' : 'Crear proyecto'}
            </button>
          </form>
        </div>

        {/* Lista */}
        <div style={s.card}>
          <div style={s.cardTitle}><FolderOpen size={15} /> Tus proyectos</div>
          <div style={s.grid}>
            {proyectos.map(p => (
              <div key={p.id} style={s.pcard}>
                <div style={s.picon}><FolderOpen size={15} color="var(--purple)" /></div>
                <div>
                  <div style={{ fontSize: '13px', fontWeight: '500' }}>{p.name}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text3)' }}>ID: {p.id}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
