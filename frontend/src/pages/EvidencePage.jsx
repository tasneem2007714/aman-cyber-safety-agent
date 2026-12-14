
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { API_BASE } from '../useChat.js'

export default function EvidencePage() {
  const [domain, setDomain] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleCheck = async (e) => {
    e.preventDefault()
    if (!domain.trim()) return

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const fd = new FormData()
      fd.append('domain', domain.trim())
      fd.append('consent', 'true')

      const res = await fetch(`${API_BASE}/api/check-url`, {
        method: 'POST',
        body: fd,
      })

      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'فشل فحص النطاق')

      setResult(data)
    } catch (err) {
      setError(err.message || 'حدث خطأ أثناء الفحص الخارجي')
    } finally {
      setLoading(false)
    }
  }

  const safe = result?.safe_browsing
  const threats = safe?.threats || []

  return (
    <div className="container" style={{ padding: '32px 16px', direction: 'rtl' }}>
      <div className="glass-card" style={{ padding: '24px', marginBottom: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
          <div>
            <h1 style={{ margin: 0, fontSize: '24px' }}>🔍 مختبر تحليل الأدلة والروابط المشبوهة</h1>
            <p style={{ margin: '6px 0 0', opacity: 0.8, fontSize: '14px' }}>
              فحص سجلات النطاقات وDNS، والتحقق من التهديدات المعروفة عبر Google Safe Browsing.
            </p>
          </div>
          <Link to="/chat" className="btn btn-primary">
            العودة للمحادثة
          </Link>
        </div>

        <form onSubmit={handleCheck} style={{ display: 'flex', gap: '10px', marginTop: '20px', flexWrap: 'wrap' }}>
          <input
            type="text"
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
            placeholder="أدخل الرابط أو النطاق للفحص (مثال: example.com)"
            style={{ flex: 1, minWidth: '240px', padding: '12px 16px', borderRadius: '12px', direction: 'ltr', textAlign: 'left' }}
            required
          />
          <button type="submit" disabled={loading} className="btn btn-primary">
            {loading ? 'جاري الفحص الخارجي...' : 'فحص النطاق الآن'}
          </button>
        </form>

        {error && (
          <div style={{ marginTop: '14px', padding: '12px', borderRadius: '10px', background: 'rgba(244,63,94,0.15)', color: '#fda4af' }}>
            ⚠️ {error}
          </div>
        )}
      </div>

      {result && (
        <>
          <div className="glass-card" style={{
            padding: '22px',
            marginBottom: '16px',
            border: `1px solid ${
              safe?.status !== 'checked'
                ? 'rgba(234,179,8,0.5)'
                : safe?.is_threat
                  ? 'rgba(244,63,94,0.6)'
                  : 'rgba(34,197,94,0.5)'
            }`
          }}>
            <h3 style={{ marginTop: 0 }}>🛡️ فحص Google Safe Browsing</h3>

            {safe?.status !== 'checked' ? (
              <div style={{ color: '#fbbf24' }}>
                ⚠️ تعذر إكمال الفحص
                <p>{safe?.message || 'خدمة الفحص غير متاحة حالياً.'}</p>
              </div>
            ) : safe.is_threat ? (
              <div style={{ color: '#fb7185' }}>
                <h3>⚠️ تحذير: عُثر على تهديد محتمل</h3>
                <p>أدرجت Google هذا الرابط ضمن نتائج التهديدات المعروفة وقت الفحص.</p>
                <b>تفاصيل التهديد:</b>
                <pre style={{ direction: 'ltr', textAlign: 'left', whiteSpace: 'pre-wrap', fontSize: '13px' }}>
                  {JSON.stringify(threats, null, 2)}
                </pre>
                <p>
                  المصدر: <a href="https://developers.google.com/safe-browsing" target="_blank" rel="noreferrer">Google Safe Browsing</a>
                </p>
              </div>
            ) : (
              <div style={{ color: '#4ade80' }}>
                <h3>✓ لم يُعثر على تهديد معروف</h3>
                <p>لم تجد Google تطابقاً مع قوائم التهديدات المعروفة وقت الفحص.</p>
              </div>
            )}

            <p style={{ fontSize: '12px', opacity: 0.75, marginBottom: 0 }}>
              هذا الفحص ليس شاملاً، وقد توجد تهديدات غير مكتشفة أو نتائج خاطئة. عدم العثور على تهديد لا يعني أن الرابط آمن 100%.
            </p>
          </div>

          <div style={{ display: 'grid', gap: '16px', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))' }}>
            <div className="glass-card" style={{ padding: '20px' }}>
              <h3 style={{ marginTop: 0 }}>🌐 بيانات التسجيل (RDAP)</h3>
              <p><b>النطاق:</b> {result.rdap?.domain}</p>
              <p><b>الحالة في السجل:</b> {result.rdap?.found ? 'مسجّل ومعروف' : result.rdap?.note}</p>
              {result.rdap?.events?.registration && (
                <p><b>تاريخ الإنشاء:</b> {result.rdap.events.registration}</p>
              )}
              {result.rdap?.nameservers?.length > 0 && (
                <div>
                  <b>خوادم الأسماء (Nameservers):</b>
                  <ul style={{ margin: '6px 0', paddingRight: '18px', direction: 'ltr', textAlign: 'left' }}>
                    {result.rdap.nameservers.map((ns) => <li key={ns}>{ns}</li>)}
                  </ul>
                </div>
              )}
            </div>

            <div className="glass-card" style={{ padding: '20px' }}>
              <h3 style={{ marginTop: 0 }}>📡 سجلات الشبكة (Google DNS)</h3>
              <p><b>عناوين الخادم (A Records):</b></p>
              <pre style={{ direction: 'ltr', textAlign: 'left', opacity: 0.85, fontSize: '13px' }}>
                {JSON.stringify(result.dns?.records?.A || [], null, 2)}
              </pre>
              <p><b>خوادم البريد (MX Records):</b></p>
              <pre style={{ direction: 'ltr', textAlign: 'left', opacity: 0.85, fontSize: '13px' }}>
                {JSON.stringify(result.dns?.records?.MX || [], null, 2)}
              </pre>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
