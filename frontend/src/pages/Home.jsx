import { Link } from 'react-router-dom'
import { AmanLogo } from '../components/Navbar'

const GUIDANCE_CARDS = [
  {
    num: '1',
    title: '1. لا تتجاوب أو ترسل أي أموال',
    desc: 'تجنب الاستسلام للمبتز؛ الرضوخ يزيد من الضغوطات ولا ينهي التهديد.',
    to: '/chat',
    tone: 'crimson',
    svg: (
      <svg viewBox="0 0 64 64" width="46" height="46">
        <circle cx="32" cy="32" r="24" fill="none" stroke="#f43f5e" strokeWidth="3" />
        <line x1="16" y1="16" x2="48" y2="48" stroke="#f43f5e" strokeWidth="3" />
      </svg>
    ),
  },
  {
    num: '2',
    title: '2. وثّق الأدلة ولقطات (SHA-256 + OCR)',
    desc: 'ارفق لقطات الشاشة داخل المحادثة، وسيقوم الوكيل باستخراج النص وحساب البصمة الرقمية.',
    to: '/chat',
    tone: 'cyan',
    svg: (
      <svg viewBox="0 0 64 64" width="46" height="46">
        <rect x="10" y="14" width="44" height="36" rx="8" fill="none" stroke="#22d3ee" strokeWidth="3" />
        <circle cx="32" cy="32" r="9" fill="none" stroke="#67e8f9" strokeWidth="3" />
      </svg>
    ),
  },
  {
    num: '3',
    title: '3. أمّن حساباتك وفعّل التحقق بخطوتين',
    desc: 'غيّر كلمات المرور فوراً وفعّل خاصية المصادقة الثنائية لحماية خصوصيتك.',
    to: '/chat',
    tone: 'purple',
    svg: (
      <svg viewBox="0 0 64 64" width="46" height="46">
        <rect x="16" y="28" width="32" height="24" rx="6" fill="none" stroke="#a855f7" strokeWidth="3" />
        <path d="M22 28 V20 C22 14 42 14 42 20 V28" fill="none" stroke="#c084fc" strokeWidth="3" />
      </svg>
    ),
  },
  {
    num: '4',
    title: '4. تواصل مع الجهات المختصة بموافقتك',
    desc: 'إعداد تقرير أدلة غير رسمي (PDF) لتقديمه لوحدة مكافحة الجرائم الإلكترونية بعد موافقتك.',
    to: '/chat',
    tone: 'emerald',
    svg: (
      <svg viewBox="0 0 64 64" width="46" height="46">
        <path d="M32 8 L52 17 V33 C52 45 43 53 32 58 C21 53 12 45 12 33 V17 Z" fill="none" stroke="#10b981" strokeWidth="3" />
        <path d="M23 33 L29 39 L41 26" fill="none" stroke="#6ee7b7" strokeWidth="3" strokeLinecap="round" />
      </svg>
    ),
  },
]

export default function Home() {
  return (
    <main className="page-wrap home-page">
      <section className="cyber-hero">
        <div className="prototype-tag">النموذج الأولي التجريبي | RoboCraft 2.0.0</div>

        <div className="hero-shield-stage">
          <AmanLogo size={165} />
        </div>

        <h1>مستشارك الرقمي السري والآمن لحمايتك من الابتزاز والاحتيال</h1>
        <p className="hero-desc">
          وكيل ذكاء اصطناعي متكامل لمساعدتك في مواجهة التهديدات الرقمية، توثيق الأدلة، والتوجيه القانوني بسرية مطلقة
        </p>

        <div className="hero-cta-row">
          <Link to="/chat" className="btn-neon-emerald">
            💬 تحدث مع أمان الآن (محادثة فورية وسرية) ←
          </Link>
        </div>
        <div className="hero-subnote">لا يتطلب تسجيل بيانات شخصية • محادثة سرية ومشفرة بالكامل</div>
      </section>

      <div className="cyber-divider">
        <span>🛡️ توجيهات الحماية الفورية والخطوات الذكية</span>
      </div>

      <section className="guidance-grid">
        {GUIDANCE_CARDS.map((card) => (
          <Link to={card.to} key={card.num} className={`guidance-card ${card.tone}`}>
            <div className="g-icon">{card.svg}</div>
            <h3>{card.title}</h3>
            <p>{card.desc}</p>
          </Link>
        ))}
      </section>

      <footer className="cyber-footer-bar">
        <span>
          📞 أرقام الطوارئ في الأردن: وحدة مكافحة الجرائم الإلكترونية (<strong>196</strong> - فرعي 5) | إدارة حماية الأسرة (<strong>110</strong>)
        </span>
        <span className="disclaimer-text">
          تنبيه: هذا النظام نموذج أولي لدعم الضحايا وتوثيق الأدلة ولا يحل محل البلاغ الرسمي
        </span>
      </footer>
    </main>
  )
}
