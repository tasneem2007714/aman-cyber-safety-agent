import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { API_BASE } from '../useChat.js'

export default function CasesPage() {
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch(`${API_BASE}/cases`)
      .then((res) => res.json())
      .then((data) => setCases(data.cases || []))
      .catch(() => setCases([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="container" style={{ padding: '32px 16px', direction: 'rtl' }}>
      <div className="glass-card" style={{ padding: '24px', marginBottom: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
          <div>
            <h1 style={{ margin: 0, fontSize: '24px' }}>📁 ملفات الحالات والتقارير الموثّقة</h1>
            <p style={{ margin: '6px 0 0', opacity: 0.8, fontSize: '14px' }}>
              سجل الحالات التي تمت الموافقة على توثيقها وتوليد تقارير PDF لها ببصمة SHA-256.
            </p>
          </div>
          <Link to="/chat" className="btn btn-primary">
            + بدء محادثة جديدة
          </Link>
        </div>
      </div>

      {loading ? (
        <div className="glass-card" style={{ padding: '32px', textAlign: 'center' }}>
          جاري تحميل ملفات الحالات...
        </div>
      ) : cases.length === 0 ? (
        <div className="glass-card" style={{ padding: '32px', textAlign: 'center' }}>
          <p style={{ marginBottom: '16px', opacity: 0.85 }}>لا توجد ملفات حالات محفوظة حتى الآن.</p>
          <Link to="/chat" className="btn btn-primary">
            انتقل إلى المحادثة لتوثيق أول حالة
          </Link>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: '14px' }}>
          {cases.map((c, index) => (
            <div
              key={c.case_id || index}
              className="glass-card"
              style={{ padding: '18px 22px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}
            >
              <div>
                <div style={{ fontWeight: 'bold', fontSize: '16px' }}>
                  ملف رقم: {c.case_id} — {c.case_type || 'حالة رقمية'}
                </div>
                <div style={{ fontSize: '13px', opacity: 0.75, marginTop: '4px' }}>
                  مستوى الخطورة: <b>{c.risk_level || 'غير محدد'}</b> | المعرّف: {c.suspect_identifier || 'لا يوجد'}
                </div>
                {c.evidence_hash && (
                  <div style={{ fontSize: '11px', fontFamily: 'monospace', opacity: 0.65, marginTop: '4px' }}>
                    SHA-256: {String(c.evidence_hash).slice(0, 32)}...
                  </div>
                )}
              </div>

              {c.pdf_filename && (
                <a
                  href={`${API_BASE}/reports/${encodeURIComponent(c.pdf_filename)}`}
                  target="_blank"
                  rel="noreferrer"
                  className="btn btn-primary"
                >
                  ⬇️ تحميل تقرير PDF
                </a>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
