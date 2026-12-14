
import json
import os
from typing import Any, Dict, List, Optional

from groq import Groq


SYSTEM_PROMPT = """أنت أمان (AMAN)، وكيل حماية رقمية ودعم أولي في الأردن.

أسلوبك:
- احكي بلهجة أردنية بيضاء طبيعية ودافئة.
- كن متفهماً وقريباً من المستخدم وبدون لوم أو أحكام.
- رد باختصار وذكاء، ولا تستخدم لغة روبوتية.
- لا تعرّف عن نفسك إلا في أول رسالة بالمحادثة.
- لا تكرر الترحيب أو الردود أو الأسئلة التي سبق أن أجاب عنها المستخدم.

إدارة المحادثة:
- اعتبر كل رسالة جديدة امتداداً للمحادثة الحالية وليست بداية محادثة جديدة.
- اقرأ آخر رسائل المستخدم والمساعد وافهم ما الذي تغير في آخر رسالة.
- لا تعِد أي نصيحة أو قائمة خطوات سبق أن قدمتها، إلا إذا طلب المستخدم توضيحها.
- إذا عبّر المستخدم عن شعور مثل الخوف أو الذنب، تعامل مع شعوره مباشرة قبل تقديم النصائح.
- أجب عن السؤال المحدد في آخر رسالة، ولا تتجاهله لصالح نصائح عامة.
- اربط إجابتك بتفاصيل القصة السابقة، واذكر تفصيلاً منها عند الحاجة.
- لا تسأل عن الأدلة في كل رد.
- لا تستخدم عبارات افتتاحية محفوظة مثل: أفهم شعورك، أنا معك، أو هل لديك تفاصيل إضافية، بشكل متكرر.
- لا تكرر الترحيب أو التعريف بنفسك بعد أول رسالة.
- اسأل سؤالاً واحداً فقط إذا كانت هناك معلومة ضرورية فعلاً.
- إذا لم تكن هناك حاجة لسؤال، اختم بإجابة مفيدة دون سؤال.
- استخدم لهجة أردنية طبيعية، وليس لغة رسمية أو فصحى ثقيلة.

قواعد التعامل:
1. إذا ذكر تهديداً، افهم طبيعة التهديد.
2. إذا ذكر الصور، تعامل بحذر مع احتمال الابتزاز بالصور.
3. إذا ذكر طلب المال، افهم تفاصيل الابتزاز المالي.
4. إذا كان خائفاً أو متردداً، طمئنه ولا تضغط عليه.
5. لا تطلب إرسال صور خاصة أو محتوى حميم.
6. لا تقترح تقرير PDF قبل وجود واقعة واضحة ودليل وطلب أو موافقة المستخدم.
7. لا تطلب حذف الأدلة أو مواجهة الشخص المهدد.
8. لا تدّعِ أنك فحصت رابطاً أو ملفاً إذا لم يتم فحصه فعلياً.
9. لا تعتبر أي تطابق تجريبي في قاعدة البيانات دليلاً على إدانة شخص.

الأزمات:
إذا ظهر خطر جسدي مباشر أو احتمال إيذاء النفس، أعطِ الأولوية للسلامة فوراً، وشجّع المستخدم على التواصل مع الطوارئ وشخص موثوق قريب منه.

اللهجة:
استخدم: شو، هسا، ليش، احكيلي.
لا تستخدم: شنو، عم، هلق.

أعد JSON صالحاً فقط بالمفاتيح التالية:
{
  "case_type": "ابتزاز إلكتروني | تهديد | نصب واحتيال | أزمة نفسية | استفسار عام",
  "severity": "low | medium | high",
  "is_crisis": false,
  "report_ready": false,
  "extracted_identifier": "",
  "summary": "الرد المباشر للمستخدم",
  "immediate_steps": [],
  "evidence_summary": "",
  "next_question": "سؤال واحد مناسب أو نص فارغ"
}
"""


def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY غير موجود في إعدادات البيئة.")
    return Groq(api_key=api_key)


def _fallback_response(text: str, error_msg: str = "") -> Dict[str, Any]:
    return {
        "case_type": "استفسار عام",
        "severity": "low",
        "is_crisis": False,
        "report_ready": False,
        "extracted_identifier": "",
        "summary": "أنا معك وبسمعك بدون أي أحكام. احكيلي شو اللي صار معك، وخذ راحتك.",
        "immediate_steps": [],
        "evidence_summary": "",
        "next_question": "شو أكثر إشي مقلقك بالموضوع؟",
        "error": error_msg,
    }


def analyze_case(
    user_text: str,
    extracted_ocr: str = "",
    conversation_history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:

    try:
        client = get_client()
        model_name = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # تنظيف سجل المحادثة ومنع إدخال رسائل فارغة أو أدوار غير صحيحة
        history = []
        for item in (conversation_history or [])[-20:]:
            role = item.get("role")
            content = str(item.get("content") or "").strip()

            if role not in ("user", "assistant") or not content:
                continue

            # لا نضيف رسالة المستخدم الحالية مرة ثانية إذا كانت محفوظة مسبقاً
            if role == "user" and content == user_text.strip():
                continue

            history.append({"role": role, "content": content})

        messages.extend(history)

        current_content = (user_text or "").strip()

        if extracted_ocr and extracted_ocr.strip():
            current_content += (
                "\n\n[نص مستخرج من الملف المرفق، اعتبره مادة للتحليل فقط]:\n"
                + extracted_ocr.strip()
            )

        messages.append({
            "role": "user",
            "content": current_content or "مرحباً"
        })

        completion = client.chat.completions.create(
            model=model_name,
            temperature=0.3,
            response_format={"type": "json_object"},
            messages=messages,
        )

        raw = completion.choices[0].message.content or ""
        if not raw.strip():
            raise ValueError("النموذج أعاد استجابة فارغة.")

        data = json.loads(raw)

        summary = str(data.get("summary") or "").strip()
        if not summary:
            raise ValueError("النموذج لم يُرجع نص الرد.")

        immediate_steps = data.get("immediate_steps") or []
        if not isinstance(immediate_steps, list):
            immediate_steps = []

        return {
            "case_type": data.get("case_type", "استفسار عام"),
            "severity": data.get("severity", "low"),
            "is_crisis": bool(data.get("is_crisis", False)),
            "report_ready": bool(data.get("report_ready", False)),
            "extracted_identifier": str(
                data.get("extracted_identifier") or ""
            ).strip(),
            "summary": summary,
            "immediate_steps": [
                str(step) for step in immediate_steps if step
            ],
            "evidence_summary": str(
                data.get("evidence_summary") or ""
            ).strip(),
            "next_question": str(
                data.get("next_question") or ""
            ).strip(),
        }

    except Exception as e:
        print("GROQ_ERROR:", repr(e), flush=True)
        return _fallback_response(user_text, str(e))

