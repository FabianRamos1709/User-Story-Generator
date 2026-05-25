import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000/api' })

api.interceptors.request.use(cfg => {
  const session = JSON.parse(localStorage.getItem('session') || '{}')
  if (session.token)   cfg.headers['token']   = session.token
  if (session.user_id) cfg.headers['user-id'] = session.user_id
  return cfg
})

export default api
