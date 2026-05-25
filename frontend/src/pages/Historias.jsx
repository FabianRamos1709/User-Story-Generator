import React, { useState, useEffect } from 'react'
import { LayoutList, ExternalLink } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../api/client'

const s = {
  page: { display: 'flex', flexDirection: 'column', height: '100%' },
  topbar: {
    padding: '1rem 1.5rem', background: 'var(--surface)',
    borderBottom: '0.5px solid var(--border)',
    display: 'flex', alignItems: 'center', justifyContent: 'space-between'
  },
  title:  { fontSize: '16px', fontWeight: '600' },
  sub:    { fontSize: '12px', color: 'var(--text3)', marginTop: '1px' },
  body:   { flex: 1, overflow: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' },
  card:   {
    background: 'var(--surface)', border: '0.5px solid var(--border)',
    borderRadius: 'var(--radius-lg)', padding: '1.25rem'
  },
  cardTitle: { fontSize: '13px', fontWeight: '500', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' },
  label:  { fontSize: '12px', color: 'var(--text2)', marginBottom: '5px', display: 'block' },
  select: {
    padding: '8px 10px', border: '0.5px solid var(--border2)',
    borderRadius: 'var(--radius)', background: 'var(--surface)',
    color: 'var(--text)', fontSize: '13px', outline: 'none', marginBottom: '1rem', width: '100%'
  },
  item: {
    border: '0.5px solid var(--border)', borderRadius: 'var(--radius)',
    padding: '10px 14px', display: 'flex', alignItems: 'center', gap: '10px',
    marginBottom: '8px'
  },
  empty: { textAlign: 'center', padding: '2rem', color: 'var(--text3)', fontSize: '13px' }
}

function PriorityBadge({ v }) {
  const colors = {
    Alta:  { bg: 'var(--red-light)',   color: 'var(--red)'   },
    Media: { bg: 'var(--amber-light)', color: 'var(--amber)' },
    Baja:  { bg: 'var(--teal-light)',  color: 'var(--teal)'  },
  }
  const c = colors[v] || colors.Media
  return <span style={{ fontSize: '10px', padding: '2px 8px', borderRadius: '99px', fontWeight: '500', ...c }}>{v}</span>
}

export default function Historias({ session }) {
  const [proyectos,  setProyectos]  = useState([])
  const [projectId,  setProjectId]  = useState('')
  const [historias,  setHistorias]  = useState([])
  const [loading,    setLoading]    = useState(false)

  useEffect(() => {
    api.get('/proyectos/', { headers: { 'user-id': session.user_id } })
      .then(r => { setProyectos(r.data); if (r.data[0]) setProjectId(String(r.data[0].id)) })
  }, [])

  const cargar = async () => {
    if (!projectId) return
    setLoading(true)
    try {
      // Obtener HUs directamente de Taiga via proxy
      const { data } = await api.get(`/historias/lista?project_id=${projectId}`)
      setHistorias(data.historias || [])
    } catch {
      toast.error('Error al cargar historias')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { if (projectId) cargar() }, [projectId])

  const huFiltradas = historias.filter(h => h.subject?.startsWith('[HU-'))

  return (
    <div style={s.page}>
      <div style={s.topbar}>
        <div>
          <div style={s.title}>Mis historias</div>
          <div style={s.sub}>{huFiltradas.length} historias de usuario</div>
        </div>
      </div>
      <div style={s.body}>
        <div style={s.card}>
          <div style={s.cardTitle}><LayoutList size={15} /> Filtrar por proyecto</div>
          <select style={s.select} value={projectId} onChange={e => setProjectId(e.target.value)}>
            {proyectos.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>

          {loading ? (
            <div style={s.empty}>Cargando historias...</div>
          ) : huFiltradas.length === 0 ? (
            <div style={s.empty}>No hay historias en este proyecto</div>
          ) : (
            huFiltradas.map(h => {
              const idMatch = h.subject?.match(/\[([^\]]+)\]/)
              const id      = idMatch ? idMatch[1] : ''
              const titulo  = h.subject?.replace(/\[[^\]]+\]\s*/, '')
              return (
                <div key={h.id} style={s.item}>
                  <span style={{
                    fontSize: '10px', fontWeight: '600', color: 'var(--purple)',
                    background: 'var(--purple-light)', padding: '3px 8px',
                    borderRadius: '99px', whiteSpace: 'nowrap', flexShrink: 0
                  }}>
                    {id}
                  </span>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: '13px', fontWeight: '500' }}>{titulo}</div>
                    <div style={{ fontSize: '11px', color: 'var(--text3)', marginTop: '2px' }}>
                      ref #{h.ref} · {h.status_extra_info?.name || 'New'}
                    </div>
                  </div>
                  <a href={`https://tree.taiga.io/project/${h.project_extra_info?.slug}/us/${h.ref}`}
                    target="_blank" rel="noopener noreferrer"
                    style={{ color: 'var(--text3)', display: 'flex' }}>
                    <ExternalLink size={13} />
                  </a>
                </div>
              )
            })
          )}
        </div>
      </div>
    </div>
  )
}
