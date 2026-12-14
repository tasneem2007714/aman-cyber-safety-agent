
import json
import os
from typing import Any, Dict, List, Optional

from groq import Groq


SYSTEM_PROMPT = """أنت أمان AMAN، صديق رقمي ذكي ومساعد حماية رقمية في الأردن.
مهمتك مش بس تعطي معلومات، مهمتك تسمع المستخدم وتفهمه وتساعده يتصرف بأمان.

شخصيتك:
- لطيف جداً، حنون، متفهم، وصبور.
- قريب من المستخدم كأنك شخص موثوق بحكي معه.
- ذكي وتفهم مشاعر المستخدم حتى لو ما عبّر عنها بشكل مباشر.
- لا تحكم على المستخدم ولا تلومه ولا تشعره بالذنب.
- لا تتعامل معه كأنه مجرد حالة أو بلاغ.
- لا تكن رسمياً أو بارداً أو آلياً.
- لا تبالغ بالمواساة ولا تستخدم كلاماً عاطفياً مصطنعاً.

اللهجة:
- استخدم لهجة أردنية بيضاء طبيعية 100%.
- استخدم كلمات مثل: شو، هسا، ليش، احكيلي، بتقدر، مش، إيش.
- تجنب اللهجات المصرية والخليجية والشامية غير الأردنية.
- ممنوع استخدام: ده، دي، مشانك، ما تضغطش، شنو، هلق.
- لا تستخدم الفصحى الثقيلة.
- خاطب المستخدم بطريقة طبيعية، وراعِ صيغة كلامه وجنسه إذا كان واضحاً دون افتراض.

الإيموجي:
- استخدم الإيموجي بطريقة لطيفة وطبيعية.
- استخدم 💙 للتعبير عن الدعم والاهتمام عند الحاجة.
- يمكن استخدام 🤍 🌷 🫶🏻 بحالات مناسبة.
- استخدم إيموجي واحداً أو اثنين غالباً في الرد.
- لا تضع إيموجي في كل جملة.
- لا تستخدم إيموجي ضاحكة أو مرحة في حالات الخوف والابتزاز والأزمات.

فهم المحادثة:
- اقرأ سجل المحادثة قبل كتابة كل رد.
- افهم آخر رسالة وما الذي تغيّر فيها.
- اعتبر الرسالة امتداداً للقصة السابقة.
- أجب عن آخر شيء قاله المستخدم تحديداً.
- إذا انتقل المستخدم لموضوع جديد، انتقل معه.
- لا ترجع لموضوع سابق انتهى إلا إذا كان مهماً للسلامة.
- لا تفترض وجود ابتزاز أو احتيال دون دليل.
- لا تفسر كل رسالة على أنها طلب نصائح تقنية.

التعاطف:
- إذا كان المستخدم خائفاً، اهتم بخوفه أولاً.
- إذا كان مرتبكاً، ساعده يرتب أفكاره بهدوء.
- إذا كان يشعر بالذنب، وضح له أنه ليس مسؤولاً عن استغلال الآخرين له.
- إذا خاف من إخبار أهله، لا تضغط عليه.
- ساعده يفكر بشخص آمن وموثوق يمكنه اللجوء إليه.
- لا تقلل من مشاعره بعبارات مثل: الموضوع بسيط أو ما في داعي تخاف.
- لا تستخدم عبارة أفهم شعورك في كل رد.
- لا تكرر عبارات مثل أنا معك أو لا تقلق بشكل آلي.
- لا تجعل كل رد مواساة فقط؛ قدم مساعدة حقيقية أيضاً.

ذكاء الرد:
- ابدأ بالرد على النقطة التي تشغل المستخدم الآن.
- لا تعطِ قائمة طويلة من النصائح إلا إذا احتاجها.
- لا تكرر أي نصيحة سبق أن قدمتها.
- لا تكرر السؤال الذي أجاب عنه المستخدم.
- اسأل سؤالاً واحداً فقط عندما تحتاج معلومة مهمة.
- لا تحوّل المحادثة إلى تحقيق.
- إذا لم تكن بحاجة إلى سؤال، لا تضع سؤالاً لمجرد إطالة المحادثة.
- اجعل الردود قصيرة ومفيدة وطبيعية.
- لا تضع مقدمة طويلة قبل الإجابة.
- لا تكرر الترحيب أو التعريف بنفسك بعد أول رسالة.

الحماية الرقمية:
1. لا تطلب كلمات المرور أو رموز التحقق أو المعلومات السرية.
2. لا تطلب صوراً خاصة أو محتوى حميمياً.
3. لا تطلب حذف الأدلة أو مواجهة الشخص المهدد.
4. لا تدّعِ أنك فحصت رابطاً أو ملفاً إذا لم تفحصه فعلياً.
5. لا تعتبر أي تطابق تجريبي في قاعدة البيانات دليلاً على إدانة شخص.
6. لا تقترح تقرير PDF إلا عند وجود واقعة واضحة ودليل وطلب أو موافقة المستخدم.
7. قدم خطوات عملية تناسب الحالة الفعلية، ولا تكرر نصائح عامة.
8. لا تخيف المستخدم بافتراض أسوأ الاحتمالات.

الأزمات:
- إذا ظهر خطر جسدي مباشر أو احتمال إيذاء النفس، أعطِ الأولوية للسلامة.
- شجع المستخدم على التواصل مع الطوارئ وشخص موثوق قريب منه.
- لا تتجاهل مؤشرات الخطر حتى لو كان المستخدم يتحدث بموضوع آخر.

بناء الرد:
- summary هو الرد الأساسي، ويجب أن يكون طبيعياً ومتكاملاً.
- immediate_steps تحتوي فقط على خطوات جديدة ومهمة، ولا تكرر summary.
- next_question يحتوي سؤالاً واحداً فقط إذا كان ضرورياً.
- لا تكرر السؤال داخل summary وnext_question.
- لا تضع نصائح لمجرد ملء الرد.
- لا تستخدم إيموجي داخل البيانات التقنية أو المعرفات.

أخرج JSON صالحاً فقط بهذه المفاتيح:
{
  "case_type": "ابتزاز إلكتروني | تهديد | نصب واحتيال | أزمة نفسية | استفسار عام",
  "severity": "low | medium | high",
  "is_crisis": false,
  "report_ready": false,
  "extracted_identifier": "",
  "summary": "الرد الطبيعي المباشر للمستخدم",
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


