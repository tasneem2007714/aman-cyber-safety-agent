import { useEffect, useRef, useState } from 'react'
import { API_BASE } from '../useChat'
import { Link, useOutletContext } from 'react-router-dom'

export default function Chat() {
  const {
    sessions = [],
    activeId,
    messages,
    busy,
    send,
    decide,
    newChat,
    selectChat,
    deleteChat,
  } = useOutletContext()

  const [text, setText] = useState('')
  const [files, setFiles] = useState([])

  const fileRef = useRef(null)
  const bottomRef = useRef(null)
  const streamRef = useRef(null)
  const shouldAutoScroll = useRef(true)

  const handleScroll = () => {
    const el = streamRef.current
    if (!el) return
    const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight
    shouldAutoScroll.current = distanceFromBottom < 120
  }

  useEffect(() => {
    if (shouldAutoScroll.current) {
      bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, busy])

  const submit = () => {
    if (!text.trim() && !files.length) return
    send(text, files)
    setText('')
    setFiles([])
  }

  return (
    <main className="chat-layout">
      {/* القائمة الجانبية: سجل المحادثات + مسار الوكيل */}
      <aside className="chat-sidebar">
        <button className="new-chat" onClick={newChat}>
          ＋ محادثة جديدة
        </button>

        <div className="sidebar-label">محادثاتك المحفوظة ({sessions.length})</div>
        <div style={{ maxHeight: '170px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '4px', marginBottom: '10px' }}>
          {sessions.map((s) => (
            <div
              key={s.id}
              onClick={() => selectChat(s.id)}
              className={`side-item ${s.id === activeId ? 'selected' : ''}`}
              style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer' }}
            >
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '155px' }}>
                💬 {s.title}
              </span>
              {sessions.length > 1 && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation()
                    deleteChat(s.id)
                  }}
                  title="حذف المحادثة"
                  style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', fontSize: '12px' }}
                >
                  ✕
                </button>
              )}
            </div>
          ))}
        </div>

        <div className="sidebar-label">مسار عمل الوكيل (AGENT TRACE)</div>
        <div className="trace-steps-list">
          <div className={`trace-step ${messages.length > 1 ? 'done' : 'active'}`}>
            <span className="trace-dot">✓</span>
            <span>استقبال وتحليل الرسالة</span>
          </div>
          <div className={`trace-step ${messages.some((m) => m.imgs?.length) ? 'done' : ''}`}>
            <span className="trace-dot">{messages.some((m) => m.imgs?.length) ? '✓' : '○'}</span>
            <span>استخراج النصوص (OCR + SHA-256)</span>
          </div>
          <div className={`trace-step ${messages.some((m) => m.role === 'user' && /[a-z0-9-]+\.[a-z]{2,}/i.test(m.content || '')) ? 'done' : ''}`}>
            <span className="trace-dot">{messages.some((m) => m.role === 'user' && /[a-z0-9-]+\.[a-z]{2,}/i.test(m.content || '')) ? '✓' : '○'}</span>
            <span>فحص الروابط والمجالات (RDAP/DNS)</span>
          </div>
          <div className={`trace-step ${messages.some((m) => m.approval) ? 'active' : ''}`}>
            <span className="trace-dot">●</span>
            <span>بوابة الموافقة البشرية (HITL)</span>
          </div>
          <div className={`trace-step ${messages.some((m) => m.pdf) ? 'done' : ''}`}>
            <span className="trace-dot">📄</span>
            <span>توليد تقرير PDF وتوثيق الأدلة</span>
          </div>
        </div>

        <div className="sidebar-label">أدوات سريعة</div>
        <Link className="side-item" to="/cases">▤ ملفات الحالات</Link>
        <Link className="side-item" to="/evidence">⌁ تحليل الأدلة</Link>

        <div className="sidebar-bottom">AMAN · LANGGRAPH AGENT</div>
      </aside>
      {/* منطقة المحادثة التفاعلية */}
      <section className="chat-main">
        <header className="chat-topline">
          <div className="topline-info">
            <div style={{ width: '34px', height: '34px', borderRadius: '10px', background: 'rgba(34,211,238,0.15)', border: '1px solid rgba(34,211,238,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '18px' }}>
              🛡️
            </div>
            <div>
              <b>المحادثة النشطة • حالة سرية وآمنة</b>
              <small>وكيل أمان للتحليل الجنائي والدعم الرقمي</small>
            </div>
          </div>
          <button onClick={newChat} className="text-button">
            محادثة جديدة ↻
          </button>
        </header>

        <div
          ref={streamRef}
          onScroll={handleScroll}
          className={`chat-stream ${messages.length ? 'has-messages' : ''}`}
        >
          {messages.map((m, i) => (
            <div key={i} className={`message-row ${m.role}`}>
              {m.role === 'assistant' && (
                <div className="assistant-mark" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '16px' }}>
                  🛡️
                </div>
              )}

              <div className="message-content">
                {m.imgs?.map((src, j) => (
                  <img className="message-image" src={src} key={j} alt="مرفق" />
                ))}
                <div className="message-text">{m.content}</div>

                {m.crisis && (
                  <div className="notice-card urgent">
                    <b>🚨 سلامتك أولاً</b>
                    <p>
                      إذا في خطر مباشر، رقم الطوارئ 911، والأحسن يكون معك شخص قريب بتثق فيه.
                    </p>
                  </div>
                )}

                {m.approval && (
                  <div className="approval-panel">
                    <b>🛡️ بوابة الموافقة والتوثيق البشري (Human-in-the-Loop)</b>
                    <p>
                      {m.approval.summary || 'راجع ملخص الحالة قبل إنشاء ملف PDF.'} لن يتم إرسال التقرير إلى أي جهة خارجية.
                    </p>
                    {m.approval.status === 'pending' && (
                      <div className="inline-actions">
                        <button className="button-primary" onClick={() => decide(i, true)}>
                          ✓ أوافق على توليد التقرير وتوثيق البلاغ بسرية
                        </button>
                        <button className="button-secondary" onClick={() => decide(i, false)}>
                          إلغاء
                        </button>
                      </div>
                    )}
                    {m.approval.status === 'working' && (
                      <span className="muted">⏳ جارٍ تجهيز التقرير وتوثيق البصمة...</span>
                    )}
                    {m.approval.status === 'done' && (
                      <span className="success-text">✅ تم إنشاء مسودة التقرير بنجاح</span>
                    )}
                    {m.approval.status === 'cancel' && <span className="muted">تم الإلغاء</span>}
                  </div>
                )}

                {m.pdf && (
                  <a
                    className="button-primary download-report"
                    href={`${API_BASE}${m.pdf}`}
                    target="_blank"
                    rel="noreferrer"
                  >
                    📄 فتح وتحميل تقرير الأدلة الموثق (PDF) ↗
                  </a>
                )}
              </div>
            </div>
          ))}

          {busy && (
            <div className="message-row assistant">
              <div className="assistant-mark" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '16px' }}>
                🛡️
              </div>
              <div className="typing-indicator">
                <i />
                <i />
                <i />
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="composer-wrap">
          <div className="composer">
            <button
              className="attach-button"
              title="إرفاق لقطة شاشة كدليل (OCR)"
              onClick={() => fileRef.current?.click()}
            >
              📎
            </button>
            <input
              ref={fileRef}
              type="file"
              accept="image/png,image/jpeg,image/webp"
              multiple
              hidden
              onChange={(e) => setFiles(Array.from(e.target.files || []))}
            />
            <textarea
              rows="1"
              value={text}
              placeholder="اكتب رسالتك هنا أو اسأل أمان عن أي خطوة…"
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  submit()
                }
              }}
            />
            <button
              className="send-button"
              disabled={busy || (!text.trim() && !files.length)}
              onClick={submit}
            >
              ➤
            </button>
          </div>
          {files.length > 0 && (
            <div className="file-chips">
              {files.map((f) => f.name).join(' · ')}{' '}
              <button onClick={() => setFiles([])}>إزالة</button>
            </div>
          )}
          <small>
            قد يخطئ الذكاء الاصطناعي. راجع المعلومات المهمة، ولا تشارك كلمات المرور أو رموز التحقق.
          </small>
        </div>
      </section>
    </main>
  )
}

