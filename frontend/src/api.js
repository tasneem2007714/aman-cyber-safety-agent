const API = 'http://localhost:8000'
export async function analyze(text, files) {
  const fd = new FormData(); fd.append('text', text)
  files.forEach(f => fd.append('files', f))
  const r = await fetch(`${API}/analyze`, { method: 'POST', body: fd })
  if (!r.ok) throw new Error('فشل التحليل'); return r.json()
}
export async function approve(thread_id, approved) {
  const fd = new FormData(); fd.append('thread_id', thread_id); fd.append('approved', approved)
  const r = await fetch(`${API}/approve`, { method: 'POST', body: fd })
  if (!r.ok) throw new Error('فشلت الموافقة'); return r.json()
}
export const pdfLink = (u) => `${API}${u}`
