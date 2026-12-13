import { useState } from 'react'
const DEMOS = [
  { label: 'تهديد بنشر صور', text: 'في واحد من 0790000001 عم يهددني إنه بينشر صوري إذا ما دفعت 300 دينار. قال معه 10 دقائق وإنه اخترق تلفوني. أنا خايفة كتير ومش قادرة أحكي لأهلي.' },
  { label: 'نصب استثمار', text: 'حدا من حساب @easy_money_jo أقنعني أحول مبلغ استثمار وبعدها اختفى وطلب مني أدفع رسوم إضافية.' },
  { label: 'حالة أزمة', text: 'تعبت كتير من التهديدات وصرت أفكر أنهي حياتي.' },
]
export default function ChatInput({ onSubmit, loading }) {
  const [text, setText] = useState(''); const [files, setFiles] = useState([])
  return (
    <div className="bg-white rounded-2xl shadow p-4 space-y-3">
      <p className="text-slate-600 text-sm">احكي اللي صار معك بكل راحة، ما حدا رح يحكم عليكِ.</p>
      <div className="flex flex-wrap gap-2">
        {DEMOS.map(d => <button key={d.label} onClick={() => setText(d.text)}
          className="text-xs bg-slate-100 hover:bg-slate-200 rounded-full px-3 py-1">{d.label}</button>)}
      </div>
      <textarea value={text} onChange={e => setText(e.target.value)} rows={5}
        className="w-full border rounded-xl p-3" placeholder="اكتبي قصتك هنا..." />
      <input type="file" accept="image/*" multiple onChange={e => setFiles([...e.target.files])} className="text-sm" />
      <button disabled={loading || !text.trim()} onClick={() => onSubmit(text, files)}
        className="w-full bg-blue-600 text-white rounded-xl py-3 font-bold disabled:opacity-50">
        {loading ? 'أمان عم يحلل الحالة...' : 'ابدئي'}</button>
    </div>
  )
}
