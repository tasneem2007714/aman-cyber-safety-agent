const PIN_KEY = 'aman_pin_code'
const EMAIL_KEY = 'aman_recovery_email'
const CAMO_ENABLED_KEY = 'aman_camo_active'

export function isConfigured() {
  return Boolean(localStorage.getItem(PIN_KEY))
}

export function isCamoEnabled() {
  return localStorage.getItem(CAMO_ENABLED_KEY) === '1' && isConfigured()
}

// يبدأ مقفولاً دائماً عند فتح الرابط أو تحديث الصفحة طالما التمويه مفعّل
export function isLocked() {
  return isCamoEnabled()
}

export function markUnlocked() {}
export function lockNow() {}

export async function savePin(pin, email = '') {
  localStorage.setItem(PIN_KEY, String(pin))
  if (email) localStorage.setItem(EMAIL_KEY, String(email))
  localStorage.setItem(CAMO_ENABLED_KEY, '1')
}

export async function checkPin(pin) {
  const saved = localStorage.getItem(PIN_KEY)
  return Boolean(saved && String(pin) === String(saved))
}

export function disableCamo() {
  localStorage.removeItem(CAMO_ENABLED_KEY)
}

export function tooManyFails() {
  return false
}

export function resetPin() {
  localStorage.removeItem(PIN_KEY)
  localStorage.removeItem(EMAIL_KEY)
  localStorage.removeItem(CAMO_ENABLED_KEY)
}

export function setReturnPath() {}
export function returnPath() {
  return '/'
}

export function useAutoLock() {}

export default {
  isConfigured,
  isCamoEnabled,
  isLocked,
  markUnlocked,
  lockNow,
  savePin,
  checkPin,
  disableCamo,
  tooManyFails,
  resetPin,
  setReturnPath,
  returnPath,
  useAutoLock,
}
