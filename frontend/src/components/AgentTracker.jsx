export default function AgentTracker({ steps }) {
  return (
    <div className="bg-white rounded-2xl shadow p-4">
      <h3 className="font-bold mb-3">🤖 خطوات الوكيل</h3>
      <ol className="space-y-2">
        {steps.map((s, i) => (
          <li key={i} className="flex gap-2 text-sm">
            <span className="text-green-600">✔</span>
            <div><div className="font-semibold">{s.tool}</div><div className="text-slate-500">{s.detail}</div></div>
          </li>))}
      </ol>
    </div>
  )
}
