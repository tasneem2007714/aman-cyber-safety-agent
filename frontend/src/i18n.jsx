import { createContext, useContext, useEffect, useState } from 'react'

// أضيفي هون أي نص جديد بالعربي والإنجليزي، واستعمليه بـ t('المفتاح')
const DICT = {
  ar: {
    setupTitle: 'إعداد رمز الفتح', setupDesc: 'اختاري رمزاً من 4 أرقام لفتح أمان من شاشة الآلة الحاسبة. واكتبي حساب استرجاع لتقدري تفتحي لو نسيتي الرمز.',
    pin: 'الرمز (4 أرقام)', pinConfirm: 'تأكيد الرمز', email: 'البريد الإلكتروني', password: 'كلمة المرور (8 أحرف أو أكثر)',
    save: 'حفظ ومتابعة', unlockTitle: 'فتح أمان', unlockDesc: 'اكتبي رمزك المكوّن من 4 أرقام.', unlock: 'فتح', forgot: 'نسيتي الرمز؟',
    recoverTitle: 'استرجاع الوصول', recoverDesc: 'سجّلي دخولك بحساب الاسترجاع لتعيين رمز جديد.', login: 'تسجيل الدخول', cancel: 'إلغاء',
    tooMany: 'محاولات خاطئة كثيرة. سجّلي دخولك بحسابك لإعادة تعيين الرمز.', wrongPin: 'الرمز غير صحيح.',
    errPin: 'الرمز لازم يكون 4 أرقام.', errMatch: 'الرمزان غير متطابقين.', errEmail: 'البريد غير صالح.', errPass: 'كلمة المرور 8 أحرف على الأقل.',
    errExists: 'هذا البريد مسجّل مسبقاً. استخدمي "نسيتي الرمز؟" لتسجيل الدخول.', errCreds: 'البريد أو كلمة المرور غير صحيحة.',
    errRate: 'محاولات كثيرة. جرّبي بعد 15 دقيقة.', errServer: 'تعذر الاتصال بالسيرفر. تأكدي إنه شغّال وجرّبي مرة ثانية.',
    note: 'نموذج أولي: يُحفظ ملخص مشفّر للرمز في هذا المتصفح، والحساب للاسترجاع فقط.',
  },
  en: {
    setupTitle: 'Set up your unlock code', setupDesc: 'Choose a 4-digit code to open Aman from the calculator screen, and add a recovery account in case you forget it.',
    pin: 'Code (4 digits)', pinConfirm: 'Confirm code', email: 'Email', password: 'Password (8+ characters)',
    save: 'Save and continue', unlockTitle: 'Open Aman', unlockDesc: 'Enter your 4-digit code.', unlock: 'Unlock', forgot: 'Forgot your code?',
    recoverTitle: 'Recover access', recoverDesc: 'Sign in with your recovery account to set a new code.', login: 'Sign in', cancel: 'Cancel',
    tooMany: 'Too many wrong attempts. Sign in with your account to reset the code.', wrongPin: 'Incorrect code.',
    errPin: 'The code must be 4 digits.', errMatch: 'The codes do not match.', errEmail: 'Invalid email.', errPass: 'Password must be at least 8 characters.',
    errExists: 'This email is already registered. Use "Forgot your code?" to sign in.', errCreds: 'Incorrect email or password.',
    errRate: 'Too many attempts. Try again in 15 minutes.', errServer: 'Could not reach the server. Make sure it is running and try again.',
    note: 'Prototype: only an encrypted hash of the code is stored in this browser; the account is for recovery only.',
  },
}

const Ctx = createContext({ lang: 'ar', setLang: () => {}, t: (k) => k })
export const useLang = () => useContext(Ctx)

export function LangProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('aman_lang') || 'ar')
  useEffect(() => {
    localStorage.setItem('aman_lang', lang)
    document.documentElement.lang = lang
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr'
  }, [lang])
  const t = (k) => DICT[lang][k] ?? DICT.ar[k] ?? k
  return <Ctx.Provider value={{ lang, setLang, t }}>{children}</Ctx.Provider>
}

export function LangToggle({ className = 'lang-btn' }) {
  const { lang, setLang } = useLang()
  return <button type="button" className={className} onClick={() => setLang(lang === 'ar' ? 'en' : 'ar')}>{lang === 'ar' ? 'EN' : 'عربي'}</button>
}
