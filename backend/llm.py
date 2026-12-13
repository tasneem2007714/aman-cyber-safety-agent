
"""Groq adapter for Aman. Supports chat and case-analysis JSON."""
import os
import json
import re
from dotenv import load_dotenv

HERE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(HERE, ".env"), override=False)
load_dotenv(os.path.join(HERE, "env"), override=False)

DEFAULT_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
FALLBACK_MODELS = list(dict.fromkeys([
    DEFAULT_MODEL,
    "openai/gpt-oss-20b"
]))


def has_llm():
    return bool((os.getenv("GROQ_API_KEY") or "").strip())


def _parse_json(content):
    text = re.sub(r"<think>.*?</think>", "", content or "", flags=re.S).strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.I)
    text = re.sub(r"\s*```$", "", text)

    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", text):
        try:
            data, _ = decoder.raw_decode(text[match.start():])
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            continue

    return None


def ask_json(system, history, user_text, images=()):
    """Generate a JSON response without mixing chat and analysis schemas."""

    if not has_llm():
        raise RuntimeError("GROQ_API_KEY غير موجود في backend/.env")

    from groq import Groq

    client = Groq(
        api_key=os.getenv("GROQ_API_KEY"),
        timeout=50.0,
        max_retries=1
    )

    messages = [{"role": "system", "content": system}]

    for item in (history or [])[-16:]:
        role = item.get("role")
        content = item.get("content", item.get("text", ""))

        if role in ("user", "assistant") and content:
            messages.append({
                "role": role,
                "content": content
            })

    messages.append({
        "role": "user",
        "content": user_text
    })

    last_error = None

    for model in FALLBACK_MODELS:
        for attempt in range(2):
            request_messages = list(messages)

            if attempt == 1:
                request_messages.append({
                    "role": "user",
                    "content": (
                        "أعد الإجابة ككائن JSON صالح فقط، "
                        "والتزم تماماً بالحقول المطلوبة في تعليمات النظام. "
                        "لا تكتب أي نص خارج JSON."
                    )
                })

            try:
                result = client.chat.completions.create(
                    model=model,
                    messages=request_messages,
                    temperature=0.3,
                    max_tokens=1800,
                    response_format={"type": "json_object"}
                )

                raw = result.choices[0].message.content or ""
                parsed = _parse_json(raw)

                if parsed is not None:
                    return parsed

                last_error = ValueError("Invalid JSON response from Groq")

            except Exception as exc:
                last_error = exc
                print(
                    f"Groq request failed ({model}, attempt={attempt + 1}): "
                    f"{type(exc).__name__}: {str(exc)[:220]}"
                )

    raise RuntimeError(
        "تعذر الحصول على JSON صالح من Groq: "
        f"{type(last_error).__name__ if last_error else 'UnknownError'}"
    )


def summarize_memory(current_summary, history):
    if not has_llm():
        return current_summary or ""

    from groq import Groq

    client = Groq(
        api_key=os.getenv("GROQ_API_KEY"),
        timeout=50.0,
        max_retries=1
    )

    instructions = """
أنت مسؤول عن تلخيص ذاكرة مساعد أمان الأردني.

أنشئ ملخصاً عربياً موجزاً يساعد المساعد على متابعة حالة المستخدم
دون تكرار الأسئلة.

احتفظ فقط بالمعلومات المهمة:
- نوع المشكلة التي أبلغ عنها المستخدم.
- التسلسل الزمني للأحداث.
- الأشخاص بأسماء مستعارة أو صفاتهم عند الحاجة.
- الأدلة الموجودة بشكل عام دون نسخ محتواها الحميم.
- الإجراءات التي اتخذها المستخدم.
- المعلومات الناقصة والأسئلة التي لم تُحسم.

قواعد مهمة:
- ميّز دائماً بين ما أبلغ عنه المستخدم وما تم التحقق منه.
- لا تعتبر الاتهامات حقائق مؤكدة.
- لا تخترع أي معلومة.
- لا تحفظ كلمات المرور أو رموز التحقق أو البيانات البنكية.
- لا تحفظ الصور الحميمة أو تفاصيلها.
- لا تكرر المعلومات الشخصية الحساسة غير الضرورية.
- إذا لم توجد معلومات مهمة، أعد ملخصاً فارغاً.

أعد JSON صالحاً فقط بهذا الشكل:
{"summary": "الملخص هنا"}
"""

    payload = {
        "previous_summary": current_summary or "",
        "conversation": history[-20:]
    }

    last_error = None

    for model in FALLBACK_MODELS:
        try:
            result = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": instructions},
                    {
                        "role": "user",
                        "content": json.dumps(payload, ensure_ascii=False)
                    }
                ],
                temperature=0.2,
                max_tokens=1200,
                response_format={"type": "json_object"}
            )

            raw = result.choices[0].message.content or ""
            parsed = _parse_json(raw)

            if isinstance(parsed, dict):
                return str(parsed.get("summary") or "").strip()[:12000]

        except Exception as exc:
            last_error = exc
            print(
                f"Memory summary failed ({model}): "
                f"{type(exc).__name__}: {str(exc)[:200]}"
            )

    print("Memory summary unavailable:", str(last_error)[:200])
    return current_summary or ""

