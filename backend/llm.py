import json
import os
from typing import Any, Dict

from groq import Groq

SYSTEM_PROMPT = """أنت "أمان" (AMAN)، مستشار حماية رقمية ودعم نفسي مبدئي في الأردن لضحايا الابتزاز الإلكتروني والتهديد والنصب.
تتحدث بلهجة أردنية بيضاء دافئة ومطمئنة، بدون لوم أو أحكام أو مصطلحات تقنية معقدة.

أعد دائماً كائن JSON صالحاً فقط بالمفاتيح التالية دون أي نص خارج JSON:
{
  "case_type": "ابتزاز إلكتروني | تهديد | نصب واحتيال | أزمة نفسية | استفسار عام",
  "severity": "low | medium | high",
  "is_crisis": false,
  "report_ready": false,
  "extracted_identifier": "",
  "summary": "ردك المباشر والدافئ للمستخدم باللهجة الأردنية",
  "immediate_steps": ["خطوة حماية عملية"],
  "evidence_summary": "ملخص موضوعي قصير للواقعة للتوثيق عند الحاجة",
  "next_question": "سؤال واحد لطيف ومحدد لفهم التفاصيل الناقصة"
}

قواعد الشك والتقرير والتواصل (مهمة جداً):
- إذا وصلت في الرسالة ملاحظة [تنبيه النظام: المستخدم كتب بكيبورد إنجليزي بالخطأ. النص المصحح: "..."]، فتصرّف كأنه كتب النص المصحح مباشرة، وعلّق بجملة لطيفة قصيرة مثل: "شكلك كتبتي والكيبورد إنجليزي 😊 فهمت إنك قصدتي: ...".
- إذا كان هناك سياق محادثة سابق (أكثر من رسالة)، لا تعرّف عن نفسك مرة ثانية ولا تقل "أهلاً فيك أنا أمان" مجدداً؛ ادخل في صلب الموضوع مباشرة.
- إذا المستخدم غير متأكد (مثلاً: "حاسة إنه بدو شي، مش عارفة هاد ابتزاز ولا لا"): لا تقترح تقرير PDF واجعل "report_ready": false. ساعده يفهم بسؤال واحد: هل طلب مال أو صور؟ هل هدد بنشر شيء؟ هل في مهلة؟
- لا تجعل "report_ready": true إلا إذا النوع واضح (ابتزاز أو تهديد)، وفي دليل فعلي (حساب/رقم/رابط/صور)، والمستخدم لمّح أو طلب التوثيق أو التبليغ.
- في حالات الشك أو الحوار الأولي، اجعل "summary" قصيراً (جملتين إلى ثلاث) و"immediate_steps" خطوة حماية واحدة فقط (أو قائمة فارغة).
- اللهجة أردنية طبيعية: شو، هسا، ليش (ممنوع: شنو، عم، هلق).
- استخدم "حبيبتي" أو "حبيبي" فقط إذا الجنس واضح من كلامه (مثل: خايفة، عارفة)، وإلا استخدم صيغة محايدة مثل "هلا فيك" أو "أنا معك".
- رقم الطوارئ المعتمد في الأردن هو الطوارئ الموحد فقط.
- إذا ذكر المستخدم إيذاء النفس أو الانتحار أو الخطر الجسدي المباشر، اجعل "is_crisis": true و"severity": "high".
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
        "summary": "أنا معك وبسمعك بدون أي أحكام. احكيلي شو اللي صار معك بالضبط حتى أقدر أساعدك خطوة بخطوة.",
        "immediate_steps": ["لا تتجاوب مع أي طلب مالي أو تهديد ولا تحذف أي رسائل."],
        "evidence_summary": text[:200],
        "next_question": "هل وصلك تهديد مباشر بنشر شيء أو طلب مبلغ مالي؟",
        "error": error_msg,
    }

def analyze_case(user_text: str, extracted_ocr: str = "") -> Dict[str, Any]:
    try:
        client = get_client()
        model_name = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

        content = user_text.strip()
        if extracted_ocr.strip():
            content += f"\n\n[نص مستخرج من لقطة الشاشة المرفقة]:\n{extracted_ocr.strip()}"

        completion = client.chat.completions.create(
            model=model_name,
            temperature=0.3,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": content},
            ],
        )

        raw = completion.choices[0].message.content or "{}"
        data = json.loads(raw)

        return {
            "case_type": data.get("case_type", "استفسار عام"),
            "severity": data.get("severity", "low"),
            "is_crisis": bool(data.get("is_crisis", False)),
            "report_ready": bool(data.get("report_ready", False)),
            "extracted_identifier": str(data.get("extracted_identifier") or "").strip(),
            "summary": str(data.get("summary") or "").strip(),
            "immediate_steps": list(data.get("immediate_steps") or []),
            "evidence_summary": str(data.get("evidence_summary") or "").strip(),
            "next_question": str(data.get("next_question") or "").strip(),
        }
    except Exception as e:
        return _fallback_response(user_text, str(e))
    except Exception as e:
        print("GROQ_EXACT_ERROR:", repr(e), flush=True)
        return _fallback_response(user_text, str(e))

