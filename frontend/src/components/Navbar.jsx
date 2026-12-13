import { Link, NavLink } from 'react-router-dom'

export function AmanLogo({ size = 40 }) {
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: '12px',
        background: 'linear-gradient(135deg, rgba(34,211,238,0.22), rgba(16,185,129,0.18))',
        border: '1px solid rgba(34, 211, 238, 0.45)',
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: Math.round(size * 0.55),
        flexShrink: 0,
        boxShadow: '0 0 12px rgba(34, 211, 238, 0.25)',
      }}
    >
      🛡️
    </div>
  )
}

const LINKS = [
  ['/', 'الرئيسية'],
  ['/chat', 'تحدّث'],
  ['/report', 'تقديم بلاغ'],
]

export default function Navbar({ camoActive, onEnableCamo, onDisableCamo }) {
  return (
    <header className="topbar">
      <Link to="/" className="brand">
        <AmanLogo size={42} />
        <div>
          <b>أمان | AMAN</b>
          <small>مستشار الحماية الذكي • رحلتك نحو الأمان والخصوصية</small>
        </div>
      </Link>

      <div className="privacy-center-pill">
        <span className="live-dot" /> سرية تامة 100%
      </div>

      <nav className="main-nav">
        {LINKS.map(([to, label]) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}
          >
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="top-actions">
        {camoActive ? (
          <button
            type="button"
            className="nav-pill"
            style={{ borderColor: 'rgba(244,63,94,0.5)', color: '#fda4af' }}
            onClick={() => {
              if (onDisableCamo) onDisableCamo()
            }}
          >
            ✕ إلغاء التمويه
          </button>
        ) : (
          <button
            type="button"
            className="nav-pill"
            onClick={() => {
              if (onEnableCamo) onEnableCamo()
            }}
          >
            ⌗ تفعيل التمويه
          </button>
        )}
        <a
          href="https://google.com"
          className="exit-button"
          title="خروج سريع وآمن من الصفحة"
        >
          خروج سريع ↗
        </a>
      </div>
    </header>
  )
}
