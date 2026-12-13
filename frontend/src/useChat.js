import { useEffect, useRef, useState } from 'react'

export const API_BASE = import.meta.env.VITE_API_URL || (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' ? 'http://127.0.0.1:8000' : '')

const SESSIONS_LIST_KEY = 'aman_all_chats_v1'
const ACTIVE_CHAT_KEY = 'aman_active_chat_id'

const createId = () =>
  crypto.randomUUID ? crypto.randomUUID() : Math.random().toString(36).slice(2) + Date.now()

const GREETING = {
  role: 'assistant',
  content: 'أهلاً فيك، أنا أمان 💙 احكي براحتك، أنا هون أسمعك وأساعدك بدون لوم أو أحكام.',
}

function loadSessions() {
  try {
    const raw = localStorage.getItem(SESSIONS_LIST_KEY)
    const parsed = raw ? JSON.parse(raw) : []
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

export default function useChat() {
  const [sessions, setSessions] = useState(() => {
    const existing = loadSessions()
    if (existing.length) return existing
    const initialId = createId()
    return [{ id: initialId, title: 'محادثة جديدة', updatedAt: Date.now(), messages: [GREETING] }]
  })

  const [activeId, setActiveId] = useState(() => {
    const savedActive = localStorage.getItem(ACTIVE_CHAT_KEY)
    const existing = loadSessions()
    if (savedActive && existing.some((s) => s.id === savedActive)) return savedActive
    return existing[0]?.id || ''
  })

  const [busy, setBusy] = useState(false)
  const busyRef = useRef(false)

  // ضمان مزامنة activeId مع أول جلسة عند البدء
  useEffect(() => {
    if (!activeId && sessions.length) {
      setActiveId(sessions[0].id)
    }
  }, [activeId, sessions])

  // حفظ جميع المحادثات تلقائياً في localStorage حتى لا تضيع عند الخروج من الموقع
  useEffect(() => {
    try {
      const serializable = sessions.map((s) => ({
        ...s,
        messages: s.messages.map(({ imgs, ...rest }) => rest),
      }))
      localStorage.setItem(SESSIONS_LIST_KEY, JSON.stringify(serializable))
      if (activeId) localStorage.setItem(ACTIVE_CHAT_KEY, activeId)
    } catch (e) {
      console.error('Failed to persist chats:', e)
    }
  }, [sessions, activeId])

  const activeSession = sessions.find((s) => s.id === activeId) || sessions[0]
  const messages = activeSession?.messages || [GREETING]

  const updateActiveMessages = (updater) => {
    const targetId = activeSession?.id
    if (!targetId) return
    setSessions((prev) =>
      prev.map((s) => {
        if (s.id !== targetId) return s
        const nextMsgs = typeof updater === 'function' ? updater(s.messages) : updater
        const firstUserMsg = nextMsgs.find((m) => m.role === 'user' && m.content)
        const autoTitle = firstUserMsg
          ? firstUserMsg.content.slice(0, 28) + (firstUserMsg.content.length > 28 ? '...' : '')
          : s.title
        return { ...s, title: autoTitle, updatedAt: Date.now(), messages: nextMsgs }
      })
    )
  }

  const newChat = () => {
    if (busyRef.current) return
    const id = createId()
    const fresh = { id, title: 'محادثة جديدة', updatedAt: Date.now(), messages: [GREETING] }
    setSessions((prev) => [fresh, ...prev])
    setActiveId(id)
  }

  const selectChat = (id) => {
    if (busyRef.current) return
    setActiveId(id)
  }

  const deleteChat = (id) => {
    if (busyRef.current) return
    setSessions((prev) => {
      const filtered = prev.filter((s) => s.id !== id)
      if (!filtered.length) {
        const freshId = createId()
        setActiveId(freshId)
        return [{ id: freshId, title: 'محادثة جديدة', updatedAt: Date.now(), messages: [GREETING] }]
      }
      if (id === activeSession?.id) {
        setActiveId(filtered[0].id)
      }
      return filtered
    })
  }

  const send = async (text, files = []) => {
    text = (text || '').trim()
    if ((!text && !files.length) || busyRef.current) return

    busyRef.current = true
    setBusy(true)

    updateActiveMessages((current) => [
      ...current,
      {
        role: 'user',
        content: text,
        imgs: files.map((file) => URL.createObjectURL(file)),
      },
    ])

    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 60000)

    try {
      const fd = new FormData()
      fd.append('session_id', activeSession.id)
      fd.append('message', text)
      files.forEach((file) => fd.append('files', file))

      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        body: fd,
        signal: controller.signal,
      })

      const data = await response.json().catch(() => ({}))
      if (!response.ok) {
        throw new Error(data.detail || `Chat error ${response.status}`)
      }

      updateActiveMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: data.reply || 'ممكن توضحلي أكثر؟',
          crisis: data.crisis,
          approval: data.approval ? { ...data.approval, status: 'pending' } : null,
        },
      ])
    } catch (error) {
      const message =
        error.name === 'AbortError'
          ? 'الرد أخذ وقتاً أطول من المتوقع. جرّب مرة ثانية.'
          : 'صار خطأ بالاتصال. تأكد إن السيرفر شغّال.'

      updateActiveMessages((current) => [
        ...current,
        { role: 'assistant', content: `⚠️ ${message}` },
      ])
    } finally {
      clearTimeout(timeout)
      busyRef.current = false
      setBusy(false)
    }
  }

  const decide = async (idx, ok) => {
    const approval = messages[idx]?.approval
    if (!approval?.thread_id || approval.status !== 'pending') return

    updateActiveMessages((current) =>
      current.map((item, i) =>
        i === idx ? { ...item, approval: { ...item.approval, status: 'working' } } : item
      )
    )

    try {
      const fd = new FormData()
      fd.append('thread_id', approval.thread_id)
      fd.append('approved', String(ok))

      const response = await fetch(`${API_BASE}/approve`, {
        method: 'POST',
        body: fd,
      })

      const data = await response.json().catch(() => ({}))
      if (!response.ok) {
        throw new Error(data.detail || 'Approval failed')
      }

      updateActiveMessages((current) => [
        ...current.map((item, i) =>
          i === idx
            ? { ...item, approval: { ...item.approval, status: ok ? 'done' : 'cancel' } }
            : item
        ),
        ok
          ? {
              role: 'assistant',
              content: data.pdf_url
                ? 'تمام، جهّزت ملف الأدلة الموثّق. تقدر تفتحه وتنزّله من الرابط 👇'
                : 'تمت الموافقة، لكن لم يظهر رابط التقرير.',
              pdf: data.pdf_url,
            }
          : {
              role: 'assistant',
              content: 'ولا يهمك، أوقفت إنشاء التقرير. أنا هون وقت ما تحتاجني.',
            },
      ])
    } catch (error) {
      updateActiveMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: 'صار خطأ أثناء تنفيذ الطلب. لا تعتبر التقرير جاهزاً قبل ظهور رابط الملف.',
        },
      ])
    }
  }

  return {
    sessions,
    activeId: activeSession?.id,
    messages,
    busy,
    send,
    decide,
    newChat,
    selectChat,
    deleteChat,
  }
}
