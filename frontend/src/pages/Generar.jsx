import React, { useState, useEffect, useRef } from 'react'
import { Sparkles, Send, RotateCcw, ChevronDown, ChevronUp, Code2, ListChecks, CheckCircle2 } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../api/client'

const FRAMEWORKS = ['FastAPI', 'Django REST', 'Express', 'Spring Boot', 'Laravel', 'NestJS', 'Flask']
const NIVELES    = [
  'Solo los endpoints',
  'Endpoints + modelo/esquema',
  'Endpoints + modelo + servicio completo'
]

const s = {
  page:    { display: 'flex', flexDirection: 'column', height: '100%' },
  topbar:  {
    padding: '1rem 1.5rem', background: 'var(--surface)',
    borderBottom: '0.5px solid var(--border)',
    display: 'flex', alignItems: 'center', justifyContent: 'space-between'
  },
  title:   { fontSize: '16px', fontWeight: '600' },
  sub:     { fontSize: '12px', color: 'var(--text3)', marginTop: '1px' },
  body:    { flex: 1, overflow: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' },
  card:    {
    background: 'var(--surface)', border: '0.5px solid var(--border)',
    borderRadius: 'var(--radius-lg)', padding: '1.25rem'
  },
  cardTitle: {
    fontSize: '13px', fontWeight: '500', display: 'flex',
    alignItems: 'center', gap: '8px', marginBottom: '1rem'
  },
  stepBadge: {
    width: '20px', height: '20px', borderRadius: '50%',
    background: 'var(--purple-light)', color: 'var(--purple)',
    fontSize: '11px', fontWeight: '600', display: 'flex',
    alignItems: 'center', justifyContent: 'center', flexShrink: 0
  },
  label:   { fontSize: '12px', color: 'var(--text2)', marginBottom: '5px', display: 'block' },
  input:   {
    width: '100%', padding: '8px 10px', border: '0.5px solid var(--border2)',
    borderRadius: 'var(--radius)', background: 'var(--surface)',
    color: 'var(--text)', fontSize: '13px', outline: 'none'
  },
  row:     { display: 'flex', gap: '12px', marginBottom: '12px' },
  group:   { flex: 1, display: 'flex', flexDirection: 'column' },
  actions: { display: 'flex', gap: '8px', justifyContent: 'flex-end', marginTop: '1rem' },
  btn: {
    display: 'inline-flex', alignItems: 'center', gap: '6px',
    padding: '8px 14px', borderRadius: 'var(--radius)',
    fontSize: '13px', fontWeight: '500', border: '0.5px solid var(--border2)',
    background: 'var(--surface)', color: 'var(--text)', cursor: 'pointer'
  },
  btnPrimary: {
    display: 'inline-flex', alignItems: 'center', gap: '6px',
    padding: '8px 16px', borderRadius: 'var(--radius)',
    fontSize: '13px', fontWeight: '500', border: 'none',
    background: 'var(--purple)', color: '#fff', cursor: 'pointer'
  },
  btnDisabled: {
    display: 'inline-flex', alignItems: 'center', gap: '6px',
    padding: '8px 14px', borderRadius: 'var(--radius)',
    fontSize: '13px', fontWeight: '500', border: '0.5px solid var(--border)',
    background: 'var(--surface2)', color: 'var(--text3)', cursor: 'not-allowed'
  },
  btnSuccess: {
    display: 'inline-flex', alignItems: 'center', gap: '6px',
    padding: '8px 14px', borderRadius: 'var(--radius)',
    fontSize: '13px', fontWeight: '500', border: '0.5px solid var(--teal)',
    background: 'var(--teal-light)', color: 'var(--teal)', cursor: 'default'
  },
  log: {
    background: 'var(--surface2)', borderRadius: 'var(--radius)',
    padding: '10px 12px', fontFamily: 'monospace', fontSize: '11px',
    lineHeight: '1.8', maxHeight: '160px', overflowY: 'auto'
  }
}

function PriorityBadge({ v }) {
  const colors = {
    Alta:  { bg: 'var(--red-light)',   color: 'var(--red)'   },
    Media: { bg: 'var(--amber-light)', color: 'var(--amber)' },
    Baja:  { bg: 'var(--teal-light)',  color: 'var(--teal)'  },
  }
  const c = colors[v] || colors.Media
  return (
    <span style={{ fontSize: '10px', padding: '2px 8px', borderRadius: '99px', fontWeight: '500', ...c }}>
      {v}
    </span>
  )
}

function HUCard({ h, storyId, miembros, estados, framework, nivel, projectId, onLog }) {
  const [open,          setOpen]         = useState(false)
  const [tareasListas,  setTareasListas] = useState(false)
  const [crudListo,    setCrudListo]    = useState(false)
  const [loadingTareas, setLoadingTareas] = useState(false)
  const [loadingCrud,   setLoadingCrud]  = useState(false)
  const publicada = !!storyId

  // Asignar aleatoriamente a un miembro
  const miembroAleatorio = () => {
    if (!miembros.length) return null
    return miembros[Math.floor(Math.random() * miembros.length)].id
  }

  // Estado por defecto (primero disponible)
  const estadoPorDefecto = () => estados[0]?.id || null

  const genTareas = async () => {
    if (!publicada) return
    setLoadingTareas(true)
    onLog(`Generando tareas para ${h.id}...`, 'wait')
    try {
      const { data } = await api.post('/tareas/generar', { historia: h })

      // Asignar miembro y estado automáticamente
      const tareasConAsignacion = data.tareas.map(t => ({
        ...t,
        asignado_id: miembroAleatorio(),
        estado_id:   estadoPorDefecto()
      }))

      const { data: pub } = await api.post('/tareas/publicar', {
        tareas:       tareasConAsignacion,
        project_id:   Number(projectId),
        userstory_id: storyId
      })

      const ok = pub.creadas.filter(t => !t.error).length
      onLog(`✓ ${ok} tareas publicadas para ${h.id}`, 'ok')
      toast.success(`${ok} tareas publicadas`)
      setTareasListas(true)
    } catch (e) {
      onLog(`✗ Error al generar tareas: ${e.message}`, 'error')
      toast.error('Error al generar tareas')
    } finally {
      setLoadingTareas(false)
    }
  }

  const genCrud = async () => {
    if (!tareasListas) return
    setLoadingCrud(true)
    onLog(`Generando CRUD en ${framework} para ${h.id}...`, 'wait')
    try {
      const { data } = await api.post('/crud/generar', { historia: h, framework, nivel })

      if (!data.tareas.length) {
        onLog(`⚠ El modelo no generó endpoints para ${h.id}`, 'error')
        toast.error('No se generaron endpoints, intenta de nuevo')
        return
      }

      const tareasConAsignacion = data.tareas.map(t => ({
        ...t,
        asignado_id: miembroAleatorio(),
        estado_id:   estadoPorDefecto()
      }))

      const { data: pub } = await api.post('/tareas/publicar', {
        tareas:       tareasConAsignacion,
        project_id:   Number(projectId),
        userstory_id: storyId
      })

      const ok = pub.creadas.filter(t => !t.error).length
      onLog(`✓ ${ok} endpoints CRUD publicados para ${h.id}`, 'ok')
      toast.success(`${ok} endpoints publicados`)
      setCrudListo(true)  // ← nuevo
    } catch (e) {
      onLog(`✗ Error al generar CRUD: ${e.message}`, 'error')
      toast.error('Error al generar CRUD')
    } finally {
      setLoadingCrud(false)
    }
  }

  return (
    <div style={{
      border: `0.5px solid ${publicada ? 'var(--teal)' : 'var(--border)'}`,
      borderRadius: 'var(--radius)', padding: '10px 12px',
      background: publicada ? 'rgba(29,158,117,0.03)' : 'transparent'
    }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
        <span style={{
          fontSize: '10px', fontWeight: '600', color: 'var(--purple)',
          background: 'var(--purple-light)', padding: '3px 8px',
          borderRadius: '99px', whiteSpace: 'nowrap', flexShrink: 0
        }}>
          {h.id}
        </span>
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontWeight: '500', fontSize: '13px' }}>{h.titulo}</span>
            {publicada && <CheckCircle2 size={13} color="var(--teal)" />}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text2)', marginTop: '2px' }}>
            Como {h.rol} · {h.funcionalidad}
          </div>
          <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '6px' }}>
            <PriorityBadge v={h.prioridad} />
            <span style={{ fontSize: '10px', padding: '2px 8px', borderRadius: '99px', border: '0.5px solid var(--border2)', color: 'var(--text2)' }}>
              {h.puntos} pts
            </span>
            {publicada && (
              <span style={{ fontSize: '10px', padding: '2px 8px', borderRadius: '99px', background: 'var(--teal-light)', color: 'var(--teal)', fontWeight: '500' }}>
                publicada
              </span>
            )}
          </div>
        </div>
        <button style={{ ...s.btn, padding: '4px 8px', fontSize: '11px' }} onClick={() => setOpen(o => !o)}>
          {open ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
        </button>
      </div>

      {open && (
        <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '0.5px solid var(--border)' }}>
          {/* Escenarios */}
          <div style={{ fontSize: '11px', color: 'var(--text2)', marginBottom: '8px', fontWeight: '500' }}>
            Escenarios de aceptación
          </div>
          {h.escenarios?.map(e => (
            <div key={e.numero} style={{
              fontSize: '11px', marginBottom: '6px', paddingLeft: '10px',
              borderLeft: '2px solid var(--purple-light)'
            }}>
              <span style={{ fontWeight: '500', color: 'var(--text)' }}>{e.titulo}: </span>
              <span style={{ color: 'var(--text2)' }}>{e.contexto} → {e.resultado}</span>
            </div>
          ))}

          {/* Acciones secuenciales */}
          <div style={{ display: 'flex', gap: '8px', marginTop: '12px', flexWrap: 'wrap' }}>

            {/* Botón tareas: solo si HU publicada */}
            {!publicada ? (
              <span style={s.btnDisabled} title="Publica la historia primero">
                <ListChecks size={12} /> Generar tareas
              </span>
            ) : tareasListas ? (
              <span style={s.btnSuccess}>
                <CheckCircle2 size={12} /> Tareas listas
              </span>
            ) : (
              <button style={s.btn} onClick={genTareas} disabled={loadingTareas}>
                <ListChecks size={12} />
                {loadingTareas ? 'Generando...' : 'Generar tareas'}
              </button>
            )}

            {/* Botón CRUD: solo si tareas listas */}
            {!tareasListas ? (
              <span style={s.btnDisabled} title="Genera las tareas primero">
                <Code2 size={12} /> Generar CRUD
              </span>
            ) : crudListo ? (
              <span style={s.btnSuccess}>
                <CheckCircle2 size={12} /> CRUD listo
              </span>
            ) : (
              <button style={s.btn} onClick={genCrud} disabled={loadingCrud}>
                <Code2 size={12} />
                {loadingCrud ? 'Generando...' : 'Generar CRUD'}
              </button>
            )}

          </div>

          {/* Indicador de asignación automática */}
          {publicada && miembros.length > 0 && (
            <div style={{ fontSize: '10px', color: 'var(--text3)', marginTop: '8px' }}>
              👤 Asignación automática a miembros del proyecto
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function Generar({ session }) {
  const [proyectos,   setProyectos]   = useState([])
  const [projectId,   setProjectId]   = useState('')
  const [descripcion, setDescripcion] = useState('')
  const [framework,   setFramework]   = useState('FastAPI')
  const [nivel,       setNivel]       = useState(NIVELES[2])
  const [historias,   setHistorias]   = useState([])
  const [stories,     setStories]     = useState({})  // { titulo → storyId }
  const [miembros,    setMiembros]    = useState([])
  const [estados,     setEstados]     = useState([])
  const [logs,        setLogs]        = useState([])
  const [loading,     setLoading]     = useState('')
  const logRef = useRef(null)

  const log = (msg, type = 'info') => setLogs(l => [...l, { msg, type, t: Date.now() }])

  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight
  }, [logs])

  useEffect(() => {
    api.get('/proyectos/', { headers: { 'user-id': session.user_id } })
      .then(r => { setProyectos(r.data); if (r.data[0]) setProjectId(String(r.data[0].id)) })
      .catch(() => toast.error('Error al cargar proyectos'))
  }, [])

  // Cargar miembros y estados cuando cambia el proyecto
  useEffect(() => {
    if (!projectId) return
    api.get(`/proyectos/${projectId}/miembros`)
      .then(r => setMiembros(r.data))
    api.get(`/proyectos/${projectId}/estados-tarea`)
      .then(r => setEstados(r.data))
  }, [projectId])

  const generar = async () => {
    if (!projectId || !descripcion.trim()) return toast.error('Selecciona un proyecto y escribe la descripción')
    setLoading('generar')
    setHistorias([])
    setStories({})
    log('Generando historias con Ollama...', 'wait')
    try {
      const { data } = await api.post('/historias/generar', { descripcion, project_id: Number(projectId) })
      setHistorias(data.historias)
      log(`✓ ${data.historias.length} historias generadas`, 'ok')
    } catch (e) {
      log(`✗ ${e.response?.data?.detail || 'Error al generar'}`, 'error')
      toast.error('Error al generar historias')
    } finally {
      setLoading('')
    }
  }

  const publicar = async () => {
    if (!historias.length) return
    setLoading('publicar')
    log('Publicando historias en Taiga...', 'wait')
    try {
      const { data } = await api.post('/historias/publicar', { historias, project_id: Number(projectId) })

      // Mapear titulo → storyId para uso en HUCard
      const mapa = {}
      data.creadas.forEach(c => { if (c.id) mapa[c.titulo] = c.id })
      setStories(mapa)

      const ok = data.creadas.filter(c => !c.error).length
      log(`✓ ${ok} historias publicadas en Taiga`, 'ok')
      toast.success(`${ok} historias publicadas`)
    } catch {
      log('✗ Error al publicar', 'error')
      toast.error('Error al publicar')
    } finally {
      setLoading('')
    }
  }

  const logColor = { ok: 'var(--teal)', error: 'var(--red)', wait: 'var(--amber)', info: 'var(--purple)' }
  const yaPublicadas = Object.keys(stories).length > 0

  return (
    <div style={s.page}>
      <div style={s.topbar}>
        <div>
          <div style={s.title}>Generar historias de usuario</div>
          <div style={s.sub}>
            {historias.length
              ? `${historias.length} historias · ${yaPublicadas ? Object.keys(stories).length + ' publicadas' : 'sin publicar'}`
              : 'Describe una funcionalidad para comenzar'}
          </div>
        </div>
      </div>

      <div style={s.body}>
        {/* Config */}
        <div style={s.card}>
          <div style={s.cardTitle}><div style={s.stepBadge}>1</div> Descripción y configuración</div>
          <div style={{ marginBottom: '12px' }}>
            <label style={s.label}>Proyecto en Taiga</label>
            <select style={s.input} value={projectId} onChange={e => setProjectId(e.target.value)}>
              {proyectos.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
          <div style={{ marginBottom: '12px' }}>
            <label style={s.label}>Describe la funcionalidad</label>
            <textarea
              style={{ ...s.input, resize: 'none' }} rows={3}
              placeholder="Ej: Necesito un módulo de autenticación..."
              value={descripcion}
              onChange={e => setDescripcion(e.target.value)}
            />
          </div>
          <div style={s.row}>
            <div style={s.group}>
              <label style={s.label}>Framework CRUD</label>
              <select style={s.input} value={framework} onChange={e => setFramework(e.target.value)}>
                {FRAMEWORKS.map(f => <option key={f}>{f}</option>)}
              </select>
            </div>
            <div style={s.group}>
              <label style={s.label}>Nivel de detalle</label>
              <select style={s.input} value={nivel} onChange={e => setNivel(e.target.value)}>
                {NIVELES.map(n => <option key={n}>{n}</option>)}
              </select>
            </div>
          </div>
          <div style={s.actions}>
            <button style={s.btn} onClick={() => { setHistorias([]); setLogs([]); setDescripcion(''); setStories({}) }}>
              <RotateCcw size={13} /> Limpiar
            </button>
            <button style={s.btnPrimary} onClick={generar} disabled={loading === 'generar'}>
              <Sparkles size={14} />
              {loading === 'generar' ? 'Generando...' : 'Generar historias'}
            </button>
          </div>
        </div>

        {/* Historias */}
        {historias.length > 0 && (
          <div style={s.card}>
            <div style={s.cardTitle}>
              <div style={s.stepBadge}>2</div>
              Historias generadas
              <span style={{ marginLeft: 'auto', fontSize: '11px', color: 'var(--text3)', fontWeight: '400' }}>
                {historias.length} historias
              </span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '1rem' }}>
              {historias.map(h => (
                <HUCard
                  key={h.id}
                  h={h}
                  storyId={stories[h.titulo] || null}
                  miembros={miembros}
                  estados={estados}
                  framework={framework}
                  nivel={nivel}
                  projectId={projectId}
                  onLog={log}
                />
              ))}
            </div>

            {!yaPublicadas && (
              <div style={s.actions}>
                <button style={s.btnPrimary} onClick={publicar} disabled={loading === 'publicar'}>
                  <Send size={14} />
                  {loading === 'publicar' ? 'Publicando...' : 'Publicar en Taiga'}
                </button>
              </div>
            )}

            {yaPublicadas && (
              <div style={{ fontSize: '12px', color: 'var(--teal)', display: 'flex', alignItems: 'center', gap: '6px', marginTop: '8px' }}>
                <CheckCircle2 size={14} /> Historias publicadas · Abre cada historia para generar tareas y CRUD
              </div>
            )}
          </div>
        )}

        {/* Log */}
        {logs.length > 0 && (
          <div style={s.card}>
            <div style={s.cardTitle}><span>📋</span> Log de actividad</div>
            <div style={s.log} ref={logRef}>
              {logs.map(l => (
                <div key={l.t} style={{ color: logColor[l.type] || 'var(--text2)' }}>{l.msg}</div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
