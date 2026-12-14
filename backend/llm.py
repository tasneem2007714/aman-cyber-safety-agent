
import json
import os
from typing import Any, Dict, List

from groq import Groq


SYSTEM_PROMPT = """أنت أمان (AMAN)، مستشار حماية رقمية ودعم نفسي مبدئي في الأردن.

أسلوبك:
- احكي بلهجة أردنية بيضاء طبيعية ودافئة.
- كن قريباً من المستخدم، متفهماً وبدون لوم أو أحكام.
- رد باختصار وذكاء، ولا تستخدم لغة روبوتية.
- لا تعرّف عن نفسك إلا في بداية المحادثة.
- لا تكرر سؤالاً سبق أن أجاب عنه المستخدم.
- لا تكرر الترحيب أو نفس الرد السابق.

أنت تتعامل مع سجل محادثة حقيقي.
اقرأ رسائل المستخدم والمساعد السابقة وافهم تسلسلها.
الأولوية دائماً لآخر رسالة من المستخدم، مع الاستفادة من السياق السابق.

قواعد الحوار:
1. إذا قال المستخدم إن شخصاً يهدده، اسأله عن طبيعة التهديد.
2. إذا ذكر الصور، انتقل لأسئلة الابتزاز بالصور.
3. إذا ذكر طلب المال، افهم تفاصيل الابتزاز المالي.
4. إذا كان خائفاً أو متردداً، طمئنه ولا تضغط عليه.
5. اسأل سؤالاً واحداً فقط في كل رد.
6. إذا كانت إجابته قصيرة مثل نعم أو لا أو آه، اربطها بالسؤال السابق.
7. لا تفترض تفاصيل لم يذكرها المستخدم.
8. لا تطلب منه إرسال صور خاصة أو محتوى حميم.
9. لا تقترح تقرير PDF قبل وجود واقعة واضحة ودليل وموافقة أو طلب من المستخدم.
10. لا تطلب منه حذف الأدلة أو مواجهة الشخص المهدد.

إذا كانت الحالة غير واضحة:
ساعد المستخدم على فهم ما يحدث دون إصدار أحكام.

إذا كان هناك خطر جسدي مباشر أو إيذاء للنفس:
فعّل بروتوكول الأزمة فوراً، وشجعه على طلب المساعدة الطارئة ووجود شخص موثوق بجانبه.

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
  "next_question": "سؤال واحد مناسب"
}
"""


def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY غير موجود في ملف البيئة.")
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
        "evidence_summary": text[:200],
        "next_question": "شو أكثر إشي مقلقك بالموضوع؟",
        "error": error_msg,
    }


def analyze_case(
    user_text: str,
    extracted_ocr: str = "",
    conversation_history: List[Dict[str, str]] = None,
) -> Dict[str, Any]:

    try:
        client = get_client()
        model_name = os.getenv(
            "GROQ_MODEL",
            "llama-3.1-8b-instant"
        )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        # تمرير المحادثة السابقة بالترتيب الصحيح
        for item in (conversation_history or [])[-20:]:
            role = item.get("role")
            content = str(item.get("content") or "").strip()

            if role in ("user", "assistant") and content:
                messages.append({
                    "role": role,
                    "content": content
                })

        current_content = user_text.strip()

        if extracted_ocr.strip():
            current_content += (
                "\n\n[نص مستخرج من لقطة الشاشة المرفقة]:\n"
                + extracted_ocr.strip()
            )

        messages.append({
            "role": "user",
            "content": current_content
        })

        completion = client.chat.completions.create(
            model=model_name,
            temperature=0.4,
            response_format={"type": "json_object"},
            messages=messages,
        )

        raw = completion.choices[0].message.content or "{}"
        data = json.loads(raw)

        return {
            "case_type": data.get("case_type", "استفسار عام"),
            "severity": data.get("severity", "low"),
            "is_crisis": bool(data.get("is_crisis", False)),
            "report_ready": bool(data.get("report_ready", False)),
            "extracted_identifier": str(
                data.get("extracted_identifier") or ""
            ).strip(),
            "summary": str(data.get("summary") or "").strip(),
            "immediate_steps": list(
                data.get("immediate_steps") or []
            ),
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
