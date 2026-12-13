import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  isConfigured,
  savePin,
  checkPin,
  resetPin,
  markUnlocked,
  returnPath,
  tooManyFails,
} from '../lock.js'

export default function CamouflageCalculator({ onUnlock }) {
  const navigate = useNavigate()
  const [configured, setConfigured] = useState(() => isConfigured())
  const [newPin, setNewPin] = useState('')
  const [confirmPin, setConfirmPin] = useState('')
  const [setupError, setSetupError] = useState('')

  const [display, setDisplay] = useState('0')
  const [prevVal, setPrevVal] = useState(null)
  const [op, setOp] = useState(null)
  const [waitingNext, setWaitingNext] = useState(false)
  const [pinError, setPinError] = useState('')

  const handleSetup = async (e) => {
    e.preventDefault()
    setSetupError('')
    if (!/^\d{4}$/.test(newPin)) {
      setSetupError('أدخل رمزاً مكوّناً من 4 أرقام فقط.')
      return
    }
    if (newPin !== confirmPin) {
      setSetupError('الرمزان غير متطابقين.')
      return
    }
    await savePin(newPin)
    setConfigured(true)
    if (onUnlock) onUnlock()
    navigate(returnPath(), { replace: true })
  }

  const handleResetPin = () => {
    resetPin()
    setNewPin('')
    setConfirmPin('')
    setPinError('')
    setDisplay('0')
    setConfigured(false)
  }

  const calculate = (a, b, operator) => {
    if (operator === '+') return a + b
    if (operator === '−') return a - b
    if (operator === '×') return a * b
    if (operator === '÷') return b !== 0 ? Number((a / b).toFixed(6)) : 'Error'
    return b
  }

  const inputDigit = (digit) => {
    setPinError('')
    if (waitingNext) {
      setDisplay(digit)
      setWaitingNext(false)
    } else {
      if (display.replace('.', '').length >= 9) return
      setDisplay(display === '0' ? digit : display + digit)
    }
  }

  const handleClear = () => {
    setDisplay('0')
    setPrevVal(null)
    setOp(null)
    setWaitingNext(false)
    setPinError('')
  }

  const handleToggleSign = () => {
    if (display === '0' || display === 'Error') return
    setDisplay(display.startsWith('-') ? display.slice(1) : '-' + display)
  }

  const handlePercent = () => {
    const val = parseFloat(display)
    if (!isNaN(val)) setDisplay(String(Number((val / 100).toFixed(6))))
  }

  const handleOperator = (nextOp) => {
    const val = parseFloat(display)
    if (prevVal === null) {
      setPrevVal(val)
    } else if (op && !waitingNext) {
      const res = calculate(prevVal, val, op)
      setDisplay(String(res))
      setPrevVal(res)
    }
    setWaitingNext(true)
    setOp(nextOp)
  }

  const handleEquals = async () => {
    if (/^\d{4}$/.test(display) && op === null) {
      if (tooManyFails()) {
        setPinError('تم تجاوز المحاولات. اضغط "نسيت الرمز؟" بالأسفل.')
        return
      }
      const ok = await checkPin(display)
      if (ok) {
        markUnlocked()
        if (onUnlock) onUnlock()
        navigate(returnPath(), { replace: true })
        return
      }
    }

    if (op !== null && prevVal !== null) {
      const val = parseFloat(display)
      const res = calculate(prevVal, val, op)
      setDisplay(String(res))
      setPrevVal(null)
      setOp(null)
      setWaitingNext(true)
    }
  }

  if (!configured) {
    return (
      <div style={{ minHeight: '100vh', background: '#000', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '16px', direction: 'rtl', fontFamily: '-apple-system, BlinkMacSystemFont, sans-serif' }}>
        <form onSubmit={handleSetup} style={{ width: '100%', maxWidth: '360px', background: '#1c1c1e', borderRadius: '28px', padding: '28px', color: '#fff' }}>
          <h2 style={{ textAlign: 'center', color: '#ff9f0a', margin: '0 0 8px', fontSize: '20px' }}>إعداد رمز الحماية</h2>
          <p style={{ textAlign: 'center', fontSize: '13px', color: '#8e8e93', marginBottom: '20px' }}>
            اختر رمزاً من 4 أرقام لفتح منصة أمان من شاشة الآلة الحاسبة.
          </p>
          <input
            type="password"
            inputMode="numeric"
            maxLength={4}
            placeholder="الرمز السري (4 أرقام)"
            value={newPin}
            onChange={(e) => setNewPin(e.target.value.replace(/\D/g, ''))}
            style={{ width: '100%', boxSizing: 'border-box', padding: '14px', marginBottom: '12px', borderRadius: '14px', background: '#2c2c2e', border: 'none', color: '#fff', textAlign: 'center', fontSize: '20px', letterSpacing: '6px' }}
            required
          />
          <input
            type="password"
            inputMode="numeric"
            maxLength={4}
            placeholder="تأكيد الرمز السري"
            value={confirmPin}
            onChange={(e) => setConfirmPin(e.target.value.replace(/\D/g, ''))}
            style={{ width: '100%', boxSizing: 'border-box', padding: '14px', marginBottom: '16px', borderRadius: '14px', background: '#2c2c2e', border: 'none', color: '#fff', textAlign: 'center', fontSize: '20px', letterSpacing: '6px' }}
            required
          />
          {setupError && <p style={{ color: '#ff453a', fontSize: '12px', textAlign: 'center', marginBottom: '12px' }}>{setupError}</p>}
          <button type="submit" style={{ width: '100%', padding: '14px', borderRadius: '14px', background: '#ff9f0a', color: '#fff', fontWeight: '600', fontSize: '16px', border: 'none', cursor: 'pointer' }}>
            حفظ وبدء الاستخدام
          </button>
        </form>
      </div>
    )
  }

  const circleBtn = {
    width: '68px',
    height: '68px',
    borderRadius: '50%',
    border: 'none',
    fontSize: '28px',
    fontWeight: '400',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    userSelect: 'none',
    fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Display", sans-serif',
  }

  const numBtn = { ...circleBtn, background: '#333333', color: '#ffffff' }
  const topBtn = { ...circleBtn, background: '#a5a5a5', color: '#000000', fontSize: '24px', fontWeight: '500' }
  const opBtn = (symbol) => ({
    ...circleBtn,
    background: op === symbol && waitingNext ? '#ffffff' : '#ff9f0a',
    color: op === symbol && waitingNext ? '#ff9f0a' : '#ffffff',
    fontSize: '32px',
  })

    return (
    <div style={{ minHeight: '100vh', background: '#000000', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '16px', direction: 'ltr' }}>
      <div style={{ width: '320px', background: '#000000', padding: '12px', borderRadius: '40px', direction: 'ltr' }}>
        <div style={{ height: '110px', display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'flex-end', padding: '0 14px 12px' }}>
          {pinError && <span style={{ color: '#ff453a', fontSize: '12px', marginBottom: '6px', direction: 'rtl' }}>{pinError}</span>}
          <div style={{ color: '#ffffff', fontSize: display.length > 7 ? '46px' : '64px', fontWeight: '300', lineHeight: 1, fontFamily: '-apple-system, BlinkMacSystemFont, sans-serif', overflow: 'hidden', textAlign: 'right', width: '100%' }}>
            {display}
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', justifyItems: 'center', direction: 'ltr' }}>
          <button type="button" onClick={handleClear} style={topBtn}>{display === '0' ? 'AC' : 'C'}</button>
          <button type="button" onClick={handleToggleSign} style={topBtn}>+/−</button>
          <button type="button" onClick={handlePercent} style={topBtn}>%</button>
          <button type="button" onClick={() => handleOperator('÷')} style={opBtn('÷')}>÷</button>

          {['7', '8', '9'].map((n) => <button key={n} type="button" onClick={() => inputDigit(n)} style={numBtn}>{n}</button>)}
          <button type="button" onClick={() => handleOperator('×')} style={opBtn('×')}>×</button>

          {['4', '5', '6'].map((n) => <button key={n} type="button" onClick={() => inputDigit(n)} style={numBtn}>{n}</button>)}
          <button type="button" onClick={() => handleOperator('−')} style={opBtn('−')}>−</button>

          {['1', '2', '3'].map((n) => <button key={n} type="button" onClick={() => inputDigit(n)} style={numBtn}>{n}</button>)}
          <button type="button" onClick={() => handleOperator('+')} style={opBtn('+')}>+</button>

          <button
            type="button"
            onClick={() => inputDigit('0')}
            style={{ ...numBtn, width: '148px', borderRadius: '34px', gridColumn: 'span 2', justifyContent: 'flex-start', paddingLeft: '28px' }}
          >
            0
          </button>
          <button type="button" onClick={() => !display.includes('.') && setDisplay(display + '.')} style={numBtn}>.</button>
          <button type="button" onClick={handleEquals} style={{ ...circleBtn, background: '#ff9f0a', color: '#ffffff', fontSize: '32px' }}>=</button>
        </div>

        <div style={{ marginTop: '20px', textAlign: 'center', direction: 'rtl' }}>
          <button
            type="button"
            onClick={handleResetPin}
            style={{ background: 'none', border: 'none', color: '#8e8e93', fontSize: '12px', cursor: 'pointer', textDecoration: 'underline' }}
          >
            نسيت الرمز؟
          </button>
        </div>
      </div>
    </div>
  )
}

  

