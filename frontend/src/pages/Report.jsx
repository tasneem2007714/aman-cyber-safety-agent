import { useState } from 'react'
import { Link } from 'react-router-dom'

export const API_BASE = import.meta.env.VITE_API_URL || (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' ? 'http://127.0.0.1:8000' : '')


const TYPES = [
  'ابتزاز إلكتروني',
  'تهديد بنشر صور',
  'نصب واحتيال',
  'انتحال هوية',
  'اختراق حساب',
  'أخرى',
]

async function readResponse(response) {
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(
      typeof data.detail === 'string'
        ? data.detail
        : `تعذر إكمال الطلب (HTTP ${response.status})`
    )
  }
  return data
}

export default function Report() {
  const [type, setType] = useState(TYPES[0])
  const [details, setDetails] = useState('')
  const [files, setFiles] = useState([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [approvalBusy, setApprovalBusy] = useState(false)

  const analyze = async (event) => {
    event.preventDefault()
    if (!details.trim() || busy) return

    setBusy(true)
    setError('')
    setResult(null)

    try {
      const body = new FormData()
      body.append(
        'text',
        `نوع الواقعة: ${type}\n\nوصف الواقعة كما قدمه المستخدم:\n${details.trim()}`
      )
      files.forEach((file) => body.append('files', file))

      const response = await fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        body,
      })
      const data = await readResponse(response)
      setResult(data)
    } catch (err) {
      setError(
        err.name === 'TypeError'
          ? 'تعذر الاتصال بالخادم. تأكدي أن Backend يعمل على المنفذ 8000.'
          : err.message || 'حدث خطأ أثناء تحليل الحالة.'
      )
    } finally {
      setBusy(false)
    }
  }

  const decide = async (approved) => {
    if (!result?.thread_id || approvalBusy) return

    setApprovalBusy(true)
    setError('')

    try {
      const body = new FormData()
      body.append('thread_id', result.thread_id)
      body.append('approved', String(approved))

      const response = await fetch(`${API_BASE}/approve`, {
        method: 'POST',
        body,
      })
      const data = await readResponse(response)
      setResult(data)
    } catch (err) {
      setError(
        err.name === 'TypeError'
          ? 'تعذر الاتصال بالخادم أثناء تنفيذ قرارك.'
          : err.message || 'تعذر تنفيذ القرار.'
      )
    } finally {
      setApprovalBusy(false)
    }
  }

  const reset = () => {
    setResult(null)
    setError('')
    setDetails('')
    setFiles([])
    setType(TYPES[0])
  }

  const analysis = result?.analysis || {}
  const pdfHref = result?.pdf_url
    ? `${API_BASE}${result.pdf_url}`
    : null

  return (
    <main className="page-wrap inner-page">
      <div className="page-heading">
        <span className="eyebrow">REPORTING CENTER</span>
        <h1>تجهيز تقرير الحالة</h1>
        <p>
          حلّل الحالة باستخدام وكيل أمان الذكي، وراجع النتيجة قبل إنشاء ملف
          التقرير. لن يتم إرسال بياناتك إلى أي جهة خارجية.
        </p>
      </div>

      <div className="two-column">
        <section className="surface-card">
          {!result ? (
            <form onSubmit={analyze}>
              <h2>تفاصيل الواقعة</h2>

              <label htmlFor="report-type">نوع الواقعة</label>
              <select
                id="report-type"
                value={type}
                onChange={(event) => setType(event.target.value)}
                disabled={busy}
              >
                {TYPES.map((item) => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>

              <label htmlFor="report-details">احكي شو صار</label>
              <textarea
                id="report-details"
                rows="8"
                value={details}
                onChange={(event) => setDetails(event.target.value)}
                placeholder="اكتبي الوقائع كما حدثت، وإذا بتتذكري التواريخ أو طريقة التواصل اذكريها. لا تضعي كلمات مرور أو رموز تحقق أو معلومات شديدة الحساسية."
                required
                minLength={8}
                disabled={busy}
              />

              <label htmlFor="report-files">مرفقات اختيارية</label>
              <input
                id="report-files"
                type="file"
                accept="image/png,image/jpeg,image/webp"
                multiple
                onChange={(event) => setFiles(Array.from(event.target.files || []))}
                disabled={busy}
              />
              <p className="small-note">
                الصور تُرفع إلى خادم المشروع لتحليلها. لا ترفقي صوراً خاصة أو
                معلومات لا تحتاج الحالة إلى توثيقها.
              </p>

              {files.length > 0 && (
                <p className="small-note">
                  عدد المرفقات المختارة: {files.length}
                </p>
              )}

              {error && <div className="error-box" role="alert">{error}</div>}

              <button
                className="button-primary"
                type="submit"
                disabled={busy || details.trim().length < 8}
              >
                {busy ? 'أمان يحلل الحالة…' : 'تحليل الحالة باستخدام AI Agent'}
              </button>
            </form>
          ) : (
            <div className="report-result">
              <div className="result-heading">
                <span className="eyebrow">AMAN AI ANALYSIS</span>
                <h2>نتيجة تحليل الحالة</h2>
              </div>

              {result.crisis && (
                <div className="caution-card" role="status">
                  <h3>تنبيه مهم</h3>
                  <p>
                    أوقف النظام إنشاء التقرير بسبب إشارة تستدعي الاهتمام
                    بالسلامة أولاً. الأولوية الآن للحصول على مساعدة مباشرة من
                    شخص موثوق أو جهة طوارئ محلية عند وجود خطر فوري.
                  </p>
                </div>
              )}

              {analysis.error && (
                <div className="error-box" role="alert">
                  لم يكتمل التحليل: {analysis.error}
                </div>
              )}

              {analysis.summary && (
                <div className="report-section">
                  <h3>ملخص الحالة</h3>
                  <p>{analysis.summary}</p>
                </div>
              )}

              <div className="report-meta">
                {analysis.case_type && (
                  <div><b>التصنيف:</b> {analysis.case_type}</div>
                )}
                {analysis.severity && (
                  <div><b>مستوى الخطورة المقدّر:</b> {analysis.severity}</div>
                )}
                {analysis.confidence && (
                  <div><b>درجة ثقة التحليل:</b> {analysis.confidence}</div>
                )}
              </div>

              {Array.isArray(analysis.red_flags) && analysis.red_flags.length > 0 && (
                <div className="report-section">
                  <h3>مؤشرات تحتاج انتباهاً</h3>
                  <ul>
                    {analysis.red_flags.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              {Array.isArray(result.steps) && result.steps.length > 0 && (
                <div className="report-section">
                  <h3>الخطوات المقترحة</h3>
                  <ul>
                    {result.steps.map((item, index) => (
                      <li key={index}>
                        {typeof item === 'string' ? item : `${item.tool}: ${item.detail}`}

                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {Array.isArray(analysis.missing_information) &&
                analysis.missing_information.length > 0 && (
                  <div className="report-section">
                    <h3>معلومات قد تساعد على استكمال المسودة</h3>
                    <ul>
                      {analysis.missing_information.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

              {Array.isArray(analysis.unverified_claims) &&
                analysis.unverified_claims.length > 0 && (
                  <div className="report-section">
                    <h3>معلومات غير متحقق منها</h3>
                    <ul>
                      {analysis.unverified_claims.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

              {error && <div className="error-box" role="alert">{error}</div>}

              {result.awaiting_approval && (
                <div className="approval-panel">
                  <h3>مراجعة وموافقة</h3>
                  <p>
                    هل توافقين على إنشاء ملف PDF محلي من نتيجة التحليل؟
                    الموافقة تنشئ ملفاً داخل المشروع فقط، ولا ترسل بلاغاً
                    للشرطة أو لأي جهة.
                  </p>
                  <div className="approval-actions">
                    <button
                      className="button-primary"
                      type="button"
                      onClick={() => decide(true)}
                      disabled={approvalBusy}
                    >
                      {approvalBusy ? 'جارٍ التنفيذ…' : 'أوافق على إنشاء ملف PDF'}
                    </button>
                    <button
                      className="button-secondary"
                      type="button"
                      onClick={() => decide(false)}
                      disabled={approvalBusy}
                    >
                      لا أوافق
                    </button>
                  </div>
                </div>
              )}

              {pdfHref && (
                <div className="success-box" role="status">
                  <b>تم إنشاء ملف التقرير محلياً</b>
                  <p>
                    هذا ملف مسودة للمراجعة فقط، وليس بلاغاً رسمياً ولم يتم
                    إرساله إلى أي جهة.
                  </p>
                  <a
                    className="inline-link"
                    href={pdfHref}
                    target="_blank"
                    rel="noreferrer"
                  >
                    فتح / تنزيل ملف PDF
                  </a>
                </div>
              )}

              {!result.awaiting_approval && !pdfHref && !result.crisis && !analysis.error && (
                <div className="caution-card">
                  <p>
                    لم يُنشئ النظام ملفاً. راجعي نتيجة التحليل أو ابدئي محادثة
                    مع أمان لاستكمال المعلومات الناقصة.
                  </p>
                </div>
              )}

              <button
                className="button-secondary"
                type="button"
                onClick={reset}
                disabled={approvalBusy}
              >
                بدء تحليل جديد
              </button>
            </div>
          )}
        </section>

        <aside className="surface-card caution-card">
          <span className="large-icon">⚖</span>
          <h3>قبل إنشاء التقرير</h3>
          <p>
            أمان يحلل المعلومات التي تقدمينها وينظمها في مسودة. نتيجة الذكاء
            الاصطناعي ليست إثباتاً قانونياً ولا حكماً على أي شخص.
          </p>
          <p>
            لا ترفقي كلمات مرور أو رموز تحقق أو صوراً خاصة. احتفظي بالأدلة
            الأصلية في مكان آمن.
          </p>
          <p className="small-note">
            هذه النسخة تنشئ ملف PDF محلياً بعد موافقتك. لا يوجد حالياً إرسال
            إلكتروني رسمي إلى وحدة الجرائم الإلكترونية.
          </p>
          <Link to="/chat" className="inline-link">
            الرجوع إلى محادثة أمان ←
          </Link>
        </aside>
      </div>
    </main>
  )
}
