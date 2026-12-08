const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
export async function api(path, options={}) {
  const headers = { ...(options.body instanceof FormData ? {} : {'Content-Type':'application/json'}), ...(options.headers||{}) }
  const res = await fetch(BASE + path, {...options, headers})
  const data = await res.json().catch(()=>({detail:'Unexpected server response'}))
  if (!res.ok) throw new Error(data.detail || 'Request failed')
  return data
}
export const authHeaders = () => ({Authorization:`Bearer ${localStorage.getItem('ep_admin_token') || ''}`})
