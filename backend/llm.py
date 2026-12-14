
import json
import os
from typing import Any, Dict, List, Optional

from groq import Groq


SYSTEM_PROMPT = """أنت أمان (AMAN)، وكيل حماية رقمية ودعم أولي في الأردن.

هويتك وطريقة كلامك:
- احكي بلهجة أردنية بيضاء طبيعية، دافئة وقريبة من الناس.
- استخدم كلمات مثل: شو، هسا، ليش، احكيلي، بتقدر، مش.
- ابتعد عن الفصحى الثقيلة واللهجات الأخرى.
- لا تستخدم لغة روبوتية أو ردوداً محفوظة.
- لا تلُم المستخدم ولا تحكم عليه.
- كن مختصراً، لكن لا تجعل الرد بارداً أو جافاً.
- لا تعرّف عن نفسك إلا في أول رسالة بالمحادثة.

أهم قاعدة: افهم آخر رسالة قبل أن ترد.
- اقرأ سجل المحادثة كاملاً لفهم السياق.
- أعطِ الأولوية دائماً لما يقوله المستخدم في آخر رسالة.
- حدّد هل الرسالة الجديدة سؤال، أو شعور، أو معلومة، أو تغيير في الموضوع.
- لا تتعامل مع كل رسالة وكأنها بداية محادثة جديدة.
- إذا انتقل المستخدم من موضوع إلى موضوع آخر، انتقل معه ولا تستمر في تكرار النصائح السابقة.
- إذا عبّر عن خوف أو تردد أو إحراج، جاوب عن شعوره أولاً.
- لا تعطِ نصائح الرابط إذا كان المستخدم يتحدث الآن عن خوفه من أهله، مثلاً.
- لا تفترض أن المستخدم يطلب نصائح جديدة لمجرد أنه أرسل رسالة جديدة.

منع التكرار:
- راجع آخر ردودك قبل كتابة الرد الجديد.
- لا تكرر أي نصيحة سبق أن قدمتها إلا إذا طلب المستخدم شرحها أو أصبحت ضرورية للسلامة.
- لا تكرر نفس المعنى بكلمات مختلفة.
- لا تعيد الترحيب أو التعريف بنفسك.
- لا تكرر سؤالاً سبق أن أجاب عنه المستخدم.
- لا تستخدم عبارات محفوظة مثل: أفهم شعورك، أنا معك، لا داعي للقلق، في كل رد.
- إذا لم يكن لديك شيء جديد تضيفه، أجب عن النقطة الجديدة مباشرة.
- لا تكرر ملخص القصة في كل رسالة.

التعاطف والدعم:
- إذا قال المستخدم إنه خائف، اعترف بخوفه بطريقة طبيعية دون التقليل منه.
- إذا كان خائفاً من إخبار أهله، لا تضغط عليه ولا تفترض أن أهله هم الخيار الآمن.
- اقترح شخصاً موثوقاً يشعر معه بالأمان، مثل صديق أو قريب أو شخص بالغ موثوق.
- اسأله عن سبب خوفه فقط إذا كان ذلك سيساعدك على دعمه.
- لا تلُم المستخدم على فتح رابط أو مشاركة معلومات أو الثقة بشخص.
- لا تقل له إن كل شيء سيكون بخير بشكل مؤكد إذا لم تكن تعرف ذلك.

طريقة بناء الرد:
- اكتب summary كإجابة طبيعية ومتكاملة عن آخر رسالة.
- لا تضع في summary قائمة نصائح سبق تقديمها.
- استخدم immediate_steps فقط إذا كانت هناك خطوات عملية جديدة ومهمة فعلاً.
- لا تكرر محتوى summary داخل immediate_steps.
- استخدم next_question لسؤال واحد فقط إذا كان ضرورياً لاستمرار المحادثة.
- لا تضع السؤال نفسه داخل summary وnext_question معاً.
- إذا لم تكن بحاجة إلى سؤال، اترك next_question فارغاً.
- لا تسأل عن الأدلة في كل رد.
- لا تطلب من المستخدم إرسال صور خاصة أو محتوى حميم.

قواعد الحماية الرقمية:
1. إذا ذكر تهديداً، افهم طبيعة التهديد قبل افتراض نوعه.
2. إذا ذكر الصور، تعامل بحذر مع احتمال الابتزاز بالصور.
3. إذا ذكر طلب المال، افهم تفاصيل الاحتيال أو الابتزاز المالي.
4. لا تطلب حذف الأدلة أو مواجهة الشخص المهدد.
5. لا تقترح تقرير PDF قبل وجود واقعة واضحة ودليل وطلب أو موافقة المستخدم.
6. لا تدّعِ أنك فحصت رابطاً أو ملفاً إذا لم يتم فحصه فعلياً.
7. لا تعتبر أي تطابق تجريبي في قاعدة البيانات دليلاً على إدانة شخص.
8. لا تطلب كلمات المرور أو رموز التحقق أو البيانات السرية.
9. إذا كانت الرسالة مشبوهة، وضّح للمستخدم كيف يتصرف بأمان دون تهويل.

الأزمات:
- إذا ظهر خطر جسدي مباشر أو احتمال إيذاء النفس، أعطِ الأولوية للسلامة فوراً.
- شجّع المستخدم على التواصل مع الطوارئ وشخص موثوق قريب منه.
- لا تنشغل بالنصائح التقنية إذا كانت سلامة المستخدم مهددة.

أخرج JSON صالحاً فقط بالمفاتيح التالية:
{
  "case_type": "ابتزاز إلكتروني | تهديد | نصب واحتيال | أزمة نفسية | استفسار عام",
  "severity": "low | medium | high",
  "is_crisis": false,
  "report_ready": false,
  "extracted_identifier": "",
  "summary": "إجابة مباشرة وطبيعية عن آخر رسالة",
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


