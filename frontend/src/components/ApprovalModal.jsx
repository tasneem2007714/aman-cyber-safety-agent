export default function ApprovalModal({ onDecide, loading }) {
  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-2xl p-6 max-w-md w-full space-y-4">
        <h3 className="text-lg font-bold">⏸️ الوكيل توقف وبانتظار قرارك</h3>
        <p className="text-slate-600 text-sm">جهّزت ملخص الحالة والأدلة. هل توافقين على إنشاء ملف الأدلة الرسمي (PDF)؟ لن يُرسل أي شيء لأي جهة بدون قرارك، وفي هذا النموذج الأولي الإرسال محاكى فقط.</p>
        <div className="flex gap-2">
          <button disabled={loading} onClick={() => onDecide(true)} className="flex-1 bg-green-600 text-white rounded-xl py-3 font-bold">نعم، اعتمد الملف</button>
          <button disabled={loading} onClick={() => onDecide(false)} className="flex-1 bg-slate-200 rounded-xl py-3">إلغاء</button>
        </div>
      </div>
    </div>
  )
}
