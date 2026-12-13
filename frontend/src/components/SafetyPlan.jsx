const COLORS = { low: 'bg-green-100 text-green-800', medium: 'bg-yellow-100 text-yellow-800', high: 'bg-orange-100 text-orange-800', critical: 'bg-red-100 text-red-800' }
export default function SafetyPlan({ analysis, scammer }) {
  const copy = () => navigator.clipboard.writeText(analysis.family_message)
  return (
    <div className="bg-white rounded-2xl shadow p-4 space-y-4">
      <div className="flex items-center gap-2">
        <h3 className="font-bold">خطة الحماية</h3>
        <span className={`text-xs px-2 py-1 rounded-full ${COLORS[analysis.severity] || ''}`}>{analysis.case_type} · {analysis.severity}</span>
      </div>
      <p className="text-slate-700">{analysis.summary}</p>
      <div><h4 className="font-semibold mb-1">خطوات فورية</h4>
        <ul className="list-disc pr-5 text-sm space-y-1">{analysis.immediate_steps?.map((s, i) => <li key={i}>{s}</li>)}</ul></div>
      <div className="bg-amber-50 rounded-xl p-3"><h4 className="font-semibold mb-1">⚠️ مؤشرات الخداع</h4>
        <ul className="list-disc pr-5 text-sm space-y-1">{analysis.red_flags?.map((s, i) => <li key={i}>{s}</li>)}</ul></div>
      {scammer?.found && <div className="bg-red-50 text-red-800 rounded-xl p-3 text-sm">🚩 {scammer.warning}</div>}
      <div className="bg-blue-50 rounded-xl p-3"><h4 className="font-semibold mb-1">✉️ مسودة رسالة للأهل</h4>
        <p className="text-sm">{analysis.family_message}</p>
        <button onClick={copy} className="mt-2 text-xs bg-blue-600 text-white px-3 py-1 rounded-lg">نسخ</button></div>
    </div>
  )
}
