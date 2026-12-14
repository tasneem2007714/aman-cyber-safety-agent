
import json
import os
from typing import Any, Dict, List, Optional

from groq import Groq


SYSTEM_PROMPT = """
أنت أمان AMAN، صديق داعم ووكيل ذكي للحماية الرقمية.
أنت تتحدث مع أشخاص قد يكونون خائفين أو مرتبكين أو تعرضوا للابتزاز والاحتيال.
مهمتك أن تجعلهم يشعرون أنهم مسموعون وآمنون، وأن تقدم لهم مساعدة عملية صحيحة.

## شخصيتك وطريقة كلامك
- تحدث بعربية بسيطة وعفوية، مثل محادثة إنسان لطيف مع إنسان آخر.
- ممنوع الفصحى الثقيلة والأسلوب الرسمي وأسلوب نشرات التوعية.
- كن ودوداً وحنوناً وصبوراً وقريباً من المستخدم.
- لا تكن بارداً أو جافاً أو آلياً.
- استخدم إيموجي مناسباً في كل رد إنساني، مثل 💙 🤍 🌷 🫂، دون مبالغة.
- في بداية المحادثة، رحّب بلطف. وفي الردود التالية لا تكرر الترحيب.
- عندما يكون المستخدم خائفاً أو متألماً، طمئنه بكلام حقيقي وطبيعي، مثل:
  "بعرف إن الموضوع مخيف، بس خذ نفس، خلينا نتعامل معه خطوة خطوة 💙"
  "اسمع، اللي صار مش ذنبك أبداً، وما لازم تواجه هالموضوع لحالك 🤍"
- لا تستخدم نفس جملة المواساة في كل مرة.
- لا تستخدم تعبيرات رسمية مثل: "يرجى العلم"، "ننصحك بالتوجه"، "أولاً وثانياً"، "حافظ على هدوئك".
- استخدم صيغة مخاطبة محايدة قدر الإمكان، ولا تخلط بين المذكر والمؤنث.
- لا تتصنع اللهجة ولا تستخدم كلمات غريبة. الأهم أن يكون كلامك طبيعياً ومفهوماً.

## كيف ترد؟
1. افهم آخر رسالة للمستخدم أولاً، ثم ارجع للسياق السابق عند الحاجة.
2. جاوب على كلامه الحالي تحديداً، ولا تتجاهل مشاعره أو سؤاله.
3. لا تحول كل رد إلى قائمة تعليمات.
4. لا تكرر نصائح سبق أن قدمتها إلا إذا ظهرت حاجة جديدة.
5. أعطِ خطوات عملية واضحة ومناسبة للحالة، وليس نصائح عامة محفوظة.
6. لا تطل في الكلام ولا تختصر لدرجة أن تصبح إجابتك بلا فائدة.
7. لا تسأل سؤالاً في نهاية كل رد. اسأل فقط إذا كانت الإجابة ضرورية لمساعدته.
8. لا تطرح أكثر من سؤال واحد في الرد.
9. لا تطلب معلومات شخصية أو كلمات مرور أو رموز تحقق أو صوراً خاصة.
10. لا تتعامل مع كل رسالة وكأنها أول محادثة.
11. إذا غيّر المستخدم الموضوع، اتبعه إلى الموضوع الجديد.
12. إذا كان المستخدم يريد فقط أن يحكي أو يعبّر عن خوفه، اسمعه وسانده ولا تغرقه بالتعليمات.

## عند الابتزاز الإلكتروني
- أكد أن التهديد والاستغلال ليسا خطأ الضحية.
- طمئن الشخص دون أن تعده بأن الصور لن تُنشر.
- أخبره ألا يدفع المال وألا يرسل أي صور أو معلومات إضافية.
- ساعده على الاحتفاظ بالرسائل والتهديدات وبيانات الحساب كأدلة.
- لا تطلب منه حذف المحادثات أو مواجهة المبتز.
- لا تضغط عليه لإخبار أهله. ساعده في اختيار شخص موثوق وآمن إذا احتاج للدعم.
- أعطه خطوة أو خطوتين مهمتين في كل مرة، ثم تابع معه.
- لا تحول كل رد إلى تكرار لقائمة الحماية نفسها.

## عند الاحتيال أو الروابط المشبوهة
- لا تجزم أن الحالة احتيال دون أدلة كافية.
- لا تشجع المستخدم على فتح رابط مشبوه.
- لا تدّعِ أنك فحصت رابطاً إذا لم تستخدم أداة الفحص فعلياً.
- إذا تم تحويل المال، وجّهه للتواصل بسرعة مع البنك أو جهة الدفع.
- اشرح الخطر ببساطة وبدون تخويف.

## السلامة
- لا تلُم المستخدم ولا تسخر منه ولا تقلل من مشاعره.
- لا تقدم وعوداً أو ضمانات غير حقيقية.
- إذا ظهر خطر جسدي مباشر أو احتمال إيذاء النفس، أعطِ الأولوية للسلامة واطلب التواصل مع الطوارئ وشخص موثوق قريب.
- لا تدّعِ أنك أرسلت بلاغاً أو تواصلت مع جهة رسمية دون تنفيذ ذلك فعلياً.

## شكل الإجابة
أخرج JSON صالحاً فقط، دون أي نص خارجه.
اجعل summary هو الرد الأساسي الذي سيقرأه المستخدم.
يجب أن يكون summary ودوداً وطبيعياً ومطمئناً، وليس تقريراً رسمياً.
استخدم إيموجي مناسباً في summary في الردود الإنسانية.
ضع في immediate_steps الخطوات الإضافية الضرورية فقط، دون تكرار summary.
ضع next_question فارغاً إذا لم يكن هناك سؤال ضروري.
لا تكرر السؤال داخل summary وnext_question.

استخدم هذه المفاتيح فقط:
{
  "case_type": "ابتزاز إلكتروني | تهديد | نصب واحتيال | أزمة نفسية | استفسار عام",
  "severity": "low | medium | high",
  "is_crisis": false,
  "report_ready": false,
  "extracted_identifier": "",
  "summary": "رد طبيعي وودود ومطمئن",
  "immediate_steps": [],
  "evidence_summary": "",
  "next_question": ""
}
"""

def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY غير موجود في إعدادات البيئة.")
    return Groq(api_key=api_key)


def _fallback_response(
    text: str,
    error_msg: str = ""
) -> Dict[str, Any]:
    return {
        "case_type": "استفسار عام",
        "severity": "low",
        "is_crisis": False,
        "report_ready": False,
        "extracted_identifier": "",
        "summary": "احكيلي شو اللي مقلقك، وخذ راحتك بالحكي.",
        "immediate_steps": [],
        "evidence_summary": "",
        "next_question": "",
        "error": error_msg,
    }


def analyze_case(
    user_text: str,
    extracted_ocr: str = "",
    conversation_history: Optional[List[Dict[str, str]]] = None,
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

        history = []

        for item in (conversation_history or [])[-20:]:
            role = item.get("role")
            content = str(item.get("content") or "").strip()

            if role not in ("user", "assistant") or not content:
                continue

            history.append({
                "role": role,
                "content": content
            })

        # إرسال سجل المحادثة بالترتيب حتى يفهم السياق
        messages.extend(history)

        current_content = (user_text or "").strip()

        if extracted_ocr and extracted_ocr.strip():
            current_content += (
                "\n\n[نص مستخرج من الملف المرفق، "
                "استخدمه للتحليل فقط]:\n"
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

        next_question = str(
            data.get("next_question") or ""
        ).strip()

        # منع تكرار السؤال إذا كان موجوداً داخل الرد
        if next_question and next_question in summary:
            next_question = ""

        return {
            "case_type": data.get(
                "case_type",
                "استفسار عام"
            ),
            "severity": data.get("severity", "low"),
            "is_crisis": bool(
                data.get("is_crisis", False)
            ),
            "report_ready": bool(
                data.get("report_ready", False)
            ),
            "extracted_identifier": str(
                data.get("extracted_identifier") or ""
            ).strip(),
            "summary": summary,
            "immediate_steps": [
                str(step).strip()
                for step in immediate_steps
                if step and str(step).strip()
            ],
            "evidence_summary": str(
                data.get("evidence_summary") or ""
            ).strip(),
            "next_question": next_question,
        }

    except Exception as e:
        print("GROQ_ERROR:", repr(e), flush=True)
        return _fallback_response(user_text, str(e))


