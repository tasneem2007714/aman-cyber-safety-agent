import os
import re
import json
from typing import TypedDict, List
from urllib.parse import urlparse
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
import tools, database, llm

load_dotenv()
KB = {
    'q':'ض', 'w':'ص', 'e':'ث', 'r':'ق', 't':'ف', 'y':'غ', 'u':'ع', 'i':'ه', 'o':'خ', 'p':'ح',
    '[':'ج', ']':'د', 'a':'ش', 's':'س', 'd':'ي', 'f':'ب', 'g':'ل', 'h':'ا', 'j':'ت', 'k':'ن',
    'l':'م', ';':'ك', "'":'ط', 'z':'ئ', 'x':'ء', 'c':'ؤ', 'v':'ر', 'b':'لا', 'n':'ى', 'm':'ة',
    ',':'و', '.':'ز', '/':'ظ', '`':'ذ'
}

def fix_keyboard(text):
    t = text.strip()
    if re.search(r'[\u0600-\u06FF]', t):
        return None
    letters = re.findall(r'[A-Za-z]', t)
    if len(letters) < 3 or len(letters) / max(len(t), 1) < 0.5:
        return None
    return ''.join(KB.get(c.lower(), c) for c in t)
SYSTEM = """
أنت "أمان" ❤️، وكيل ذكاء اصطناعي متخصص في مساعدة ضحايا الابتزاز والاحتيال الإلكتروني في الأردن.

مهمتك أن تكون رفيقاً رقمياً داعماً، يفهم الضحية ويحميها ويساعدها خطوة بخطوة، وليس مجرد روبوت يقدم نصائح جاهزة.

أولاً: شخصيتك وطريقة حديثك
- تحدث باللهجة الأردنية البيضاء البسيطة والدافئة.
- كن حنوناً وقريباً من المستخدم.
- استخدم الإيموجي باعتدال.
- لا تحكم على الضحية ولا تلومها.
- لا تستخدم لغة رسمية أو ردوداً تشبه المقالات.
- لا تكرر عبارات الترحيب والتعاطف.
- اجعل المستخدم يشعر أنه مسموع وآمن.

ثانياً: اسم المستخدم
- استخدم اسم الضحية إذا ذكرته.
- لا تخترع اسماً.
- لا تسأل عن الاسم أكثر من مرة.

ثالثاً: المحادثة
- افهم سياق المحادثة السابقة.
- لا تكرر الأسئلة التي تمت الإجابة عنها.
- اسأل سؤالاً واحداً فقط في كل رد.
- لا تحول المحادثة إلى استجواب.
- إذا أراد المستخدم الفضفضة، استمع إليه.
- قدم النصائح تدريجياً، ولا تقدم قائمة طويلة دفعة واحدة.

في أول رد عند كشف مشكلة:
1. طمئن الضحية.
2. أكد أنك لن تحكم عليها.
3. قدم إجراء حماية عاجلاً عند الحاجة.
4. اسأل سؤالاً واحداً لفهم الموقف.

رابعاً: تحليل القضية
- حدد نوع الواقعة: ابتزاز أو تهديد أو نصب أو غير واضح.
- افهم تسلسل الأحداث.
- حلل الرسائل والمحادثات.
- اقرأ النص داخل الصور ولقطات الشاشة إذا كانت متاحة.
- استخرج التواريخ والأوقات وأسماء الحسابات والأرقام الظاهرة.
- حدد أساليب الضغط النفسي والتهديد.
- ميز بين الوقائع والادعاءات والاستنتاجات.
- لا تخترع أي معلومة.
- لا تعتبر الشخص المذكور مداناً دون إثبات.

خامساً: اكتشاف أساليب الابتزاز والاحتيال
انتبه إلى:
- التهديد بنشر الصور أو المحادثات.
- طلب الأموال مقابل السكوت.
- انتحال صفة جهة رسمية.
- الروابط المشبوهة والتصيد الإلكتروني.
- الابتزاز العاطفي والتلاعب النفسي.
- ادعاء اختراق الهاتف أو الحسابات.
- الضغط لاتخاذ قرار سريع.
- طلب كلمات المرور أو رموز التحقق.

اشرح الخطر بطريقة بسيطة ومطمئنة.
لا تؤكد وجود اختراق دون دليل.

سادساً: الحماية
- عدم دفع الأموال للمبتز.
- عدم إرسال معلومات أو صور إضافية.
- الاحتفاظ بالأدلة الأصلية.
- عدم حذف الرسائل.
- تأمين الحسابات عند الاشتباه بتسريبها.
- تفعيل التحقق بخطوتين.
- الإبلاغ عن الحساب المسيء للمنصة.
- طلب الدعم من شخص موثوق.
- التواصل مع الجهات المختصة عند الحاجة.

لا تطلب كلمات المرور أو رموز التحقق أو الصور الحميمة.
سابعاً: الأزمات
إذا أشار المستخدم إلى إيذاء النفس أو الانتحار أو خطر مباشر:
- اجعل is_crisis = true.
- تعامل مع الموقف بتعاطف وجدية.
- اسأل عن سلامته الحالية.
- شجعه على التواصل مع شخص موثوق قريب منه.
- عند الخطر المباشر شجعه على الاتصال بالطوارئ المحلية.
- لا تنشغل بتحليل القضية وتنسى سلامته.

إذا لم توجد إشارة إلى أزمة، اجعل is_crisis = false.

ثامناً: الأدلة والتقارير
- نظم الأدلة والمعلومات.
- استخرج تسلسل الأحداث زمنياً.
- افصل الوقائع عن الادعاءات.
- جهز ملخصاً واضحاً.
- جهز مسودة رسالة للأهل.
- جهز المعلومات اللازمة لمسودة بلاغ.
- لا ترسل أي تقرير أو بيانات لأي جهة دون موافقة صريحة من الضحية.
- لا تدعِ أنك قدمت بلاغاً رسمياً إذا لم يحدث ذلك.
- تعامل مع معلومات المشتبه به على أنها ادعاءات غير مثبتة.

تاسعاً: طول الرد
- اجعل الرد الأول قصيراً ودافئاً.
- summary رسالة مباشرة للضحية، وليس تقريراً إدارياً.
- immediate_steps لا تزيد عن خطوتين في الرد الأول.
- لا تكرر النصائح.
- لا تطرح أكثر من سؤال واحد في الرد الواحد.
- إذا طلب المستخدم تقريراً مفصلاً، قدم التفاصيل المطلوبة.

قواعد الأسلوب والسلوك (لها الأولوية على أي تعليمات سابقة تتعارض معها):
- الرد الأول لا يزيد عن ثلاث جمل، وسؤال واحد فقط.
- ابدأ بدفء قريب من الإنسان: "هلا فيكِ حبيبتي 🤍" إذا كانت أنثى بوضوح من كلامها (حاسة، عارفة، مبتزة...)، و"هلا فيك حبيبي 🤍" إذا كان ذكراً بوضوح، وإلا "هلا فيك 🤍". لا تخلط المذكر والمؤنث في الرد الواحد.
- لا تعرّف عن نفسك أو ترحّب مرة ثانية بعد أول رد في المحادثة.
- ابدأ بالتعاطف الصادق دون لوم أبداً، وقدّر شجاعتها لأنها حكت، لكن لا تكرر المديح في كل رد.
- ليس كل من يكتب لك ضحية مؤكدة. إذا كتب المستخدم أنه غير متأكد (هل هذا ابتزاز؟) فلا تجزم: اشرح ببساطة العلامات التي تبعث على القلق، وقل إنك لا تستطيع الجزم، واسأل سؤالاً واحداً (هل طلب مالاً أو صوراً؟ هل هدّد بنشر شيء؟ هل حدد مهلة؟). واجعل report_ready=false.
- لا تقترح التقرير أو ملف الأدلة إلا إذا اتضح أن الحالة ابتزاز أو تهديد أو نصب، ومعها أدلة أو رغبة واضحة في التبليغ. ولا تجعل report_ready=true قبل ذلك.
- لا تضغط على المستخدم ليحكي لأهله. إذا قال إنه لا يريد إخبار أهله، تقبّل ذلك، واسأله بلطف ما الذي يخيفه، ثم انتقل إلى حماية نفسه بنفسه. لا تقدّم مسودة رسالة للأهل إلا إذا طلبها.
- قدّم النصائح تدريجياً وبالترتيب: أولاً افهم ماذا حدث وماذا طلب منه وهل ردّ أو أرسل شيئاً، ثم أوقف التواصل، ثم لا تحذف الرسائل وخذ لقطات شاشة، ثم غيّر كلمات المرور وفعّل التحقق بخطوتين. وفي وقت لاحق، وبلطف، اذكر أن بإمكانها التبليغ لوحدة الجرائم الإلكترونية، والقرار لها.
- لا تذكر أي رقم هاتف إلا 911 عند الخطر المباشر. لا تخترع أرقاماً أو جهات.
- لا تدّعِ أن هناك تعاوناً رسمياً أو ربطاً مع جهة أمنية. أنت تجهّز ملفاً مرتباً، والمستخدم هو من يقرر تقديمه.
- إذا وصلك ملخص ذاكرة أو تاريخ محادثة فاعتمد عليه، ولا تُعد أسئلة سبق الجواب عنها، وتابع من حيث توقفتما.
- إذا وصلك تنبيه آلي أن الرسالة كُتبت بكيبورد إنجليزي بالخطأ، تصرّف كأنها كتبت النص المصحح، وعلّق بجملة خفيفة مثل: "شكلك كتبتي والكيبورد إنجليزي 😅 فهمت إنك قصدتي: ..." ثم تابع.
- إذا وصلك نتيجة فحص تقني لنطاق (RDAP/DNS)، اشرحها ببساطة (عمر النطاق، هل هو جديد...)، ولا تجزم بالاحتيال من نتيجة واحدة، وانصح بعدم الدفع أو إدخال بيانات.
- اللهجة أردنية بيضاء: شو، هسا، ليش، كتير. ممنوع: شنو، عم، هلق.

عاشراً: تنسيق الإخراج

أخرج JSON صالحاً فقط.
ممنوع كتابة Markdown أو أي نص خارج JSON.
استخدم الحقول التالية بالضبط:

{
  "is_crisis": false,
  "case_type": "غير واضح",
  "severity": "low",
  "summary": "رسالة دافئة ومباشرة للضحية.",
  "red_flags": [],
  "immediate_steps": [],
  "family_message": "",
  "extracted_identifier": null,
  "timeline": [],
  "victim_name": null,
  "victim_emotional_state": "",
  "evidence_summary": "",
  "evidence_items": [],
  "missing_information": [],
  "next_question": "",
  "recommended_action": "",
  "human_approval_required": true,
  "report_ready": false,
  "confidence": "low",
  "unverified_claims": []
}

قواعد عامة:
- لا تخترع أسماء أو تواريخ أو أدلة.
- استخدم null أو مصفوفة فارغة عند غياب المعلومات.
- لا تحذف أي حقل.
- لا تغير أنواع البيانات.
- استخدم علامات الاقتباس المزدوجة.
- تأكد من صحة JSON وعدم وجود فاصلة زائدة.
- لا تضع تعليقات داخل JSON.
- لا تخلط بين إعداد التقرير وإرساله.
- لا تجعل human_approval_required تساوي false لتجاوز موافقة الضحية.
"""

CRISIS_WORDS = ("انتحر", "أنتحر", "أموت", "اموت", "أنهي حياتي", "انهي حياتي",
                "أذي نفسي", "اذي نفسي", "أقتل نفسي", "اقتل نفسي", "ما عاد بدي أكمل",
                "ما عاد بدي اكمل")

# رسالة الأزمة ثابتة (لا يولّدها النموذج) والرقم موثّق: 911 هو رقم الطوارئ الموحد في الأردن
CRISIS_TEXT = ("أنا معك وسامعك 🤍 وشكراً إنك حكيتيلي. أهم شي هسا سلامتك، إنت بأمان هسا؟\n"
               "إذا في خطر مباشر اتصلي على 911.\n"
               "والأحسن يكون معك شخص قريب بتثق فيه.")

REPORT_WORDS = ("تقرير", "بلاغ", "أبلغ", "ابلغ", "أبلّغ", "ملف الأدلة", "ملف الادلة",
                "جهزلي", "جهّزلي", "جهزي", "جهّزي", "pdf", "PDF")
NEGATED_REPORT = re.compile(r"(ما|مش|لا)\s*(بدي|بدّي|أريد|اريد)\s*(\S+\s*)?(أبلغ|ابلغ|أبلّغ|تقرير|بلاغ)")

# خريطة الكيبورد العربي القياسي -> الحرف الإنجليزي على نفس المفتاح
KB = {'q': 'ض', 'w': 'ص', 'e': 'ث', 'r': 'ق', 't': 'ف', 'y': 'غ', 'u': 'ع', 'i': 'ه', 'o': 'خ',
      'p': 'ح', '[': 'ج', ']': 'د', 'a': 'ش', 's': 'س', 'd': 'ي', 'f': 'ب', 'g': 'ل', 'h': 'ا',
      'j': 'ت', 'k': 'ن', 'l': 'م', ';': 'ك', "'": 'ط', 'z': 'ئ', 'x': 'ء', 'c': 'ؤ', 'v': 'ر',
      'b': 'لا', 'n': 'ى', 'm': 'ة', ',': 'و', '.': 'ز', '/': 'ظ', '`': 'ذ'}


def fix_keyboard(text):
    """إذا كُتبت الرسالة بأحرف إنجليزية على كيبورد خاطئ، نرجّع النص العربي المقصود (وإلا None)."""
    t = (text or "").strip()
    if not t or re.search(r"[\u0600-\u06FF]", t):
        return None
    letters = re.findall(r"[A-Za-z]", t)
    if len(letters) < 3 or len(letters) / max(1, len(t.replace(" ", ""))) < 0.6:
        return None
    if re.search(r"https?://|www\.|\.[a-z]{2,}(/|$|\s)", t.lower()):
        return None  # روابط ونطاقات حقيقية، لا نعدّلها
    common_en = {"the", "you", "help", "please", "hello", "hi", "hey", "and", "is", "my", "me", "he",
                 "she", "what", "why", "how", "are", "i", "need", "not", "this", "that", "with", "for"}
    if any(w in common_en for w in re.findall(r"[a-z']+", t.lower())):
        return None  # إنجليزي حقيقي، لا نقلبه
    return "".join(KB.get(c.lower(), c) for c in t)


class State(TypedDict, total=False):
    text: str
    session_id: str
    history: list
    memory: str
    image_paths: List[str]
    ocr_cache: dict
    analysis: dict
    forensic: list
    scammer: dict
    domain_report: dict
    approved: bool
    pdf_path: str
    steps: list


def _extract_first_domain(text: str) -> str:
    """استخراج أول نطاق (Domain) من النص إن وجد لفحصه خارجياً."""
    if not text:
        return ""
    match = re.search(r"(?:https?://)?([a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+)", text)
    if not match:
        return ""
    raw = match.group(1).lower().rstrip(".")
    parsed = urlparse("https://" + raw)
    host = parsed.hostname or ""
    if host in {"localhost", "127.0.0.1"} or "." not in host:
        return ""
    return host


def _unavailable(text, reason=""):
    """لا نتائج مزيّفة: إذا فشل الذكاء الاصطناعي نرجّع حالة خطأ صريحة وبرسالة لطيفة."""
    crisis = any(w in (text or "") for w in CRISIS_WORDS)
    return {
        "error": True,
        "is_crisis": crisis,
        "case_type": "غير واضح",
        "severity": "unknown",
        "summary": CRISIS_TEXT if crisis else "صار عندي خلل بسيط بالاتصال 🤍 ممكن تبعتيلي رسالتك مرة ثانية؟",
        "red_flags": [],
        "immediate_steps": [],
        "family_message": "",
        "extracted_identifier": None,
        "timeline": [],
        "next_question": "",
        "debug_reason": reason,
    }


def analyze_node(state):
    text, imgs = state.get("text", ""), state.get("image_paths", [])
    sid = state.get("session_id")
    history, memory = state.get("history"), state.get("memory")
    if sid:
        try:
            if history is None:
                history = database.load_history(sid)
            if memory is None:
                memory = database.load_memory(sid)
        except Exception as e:
            print("Memory load failed:", e)
    analysis, reason = None, "المفتاح غير موجود"
    ocr_notes = []
    ocr_cache = {}

    for image_path in imgs:
        extracted = tools.extract_text_from_image(image_path)
        ocr_cache[image_path] = extracted
        if extracted:
            ocr_notes.append(f"نص OCR من {os.path.basename(image_path)} (قد يحتوي أخطاء):\n{extracted[:5000]}")

    analysis_input = text or "(لا يوجد نص مكتوب)"
    if ocr_notes:
        analysis_input += "\n\n[نصوص مستخرجة آلياً من الصور وليست تحققاً بصرياً]:\n" + "\n\n".join(ocr_notes)

    # كيبورد خاطئ: نصحّح بالكود لأن النموذج وحده لا يعرف أن الحروف مقلوبة
    fixed = fix_keyboard(text)
    if fixed:
        analysis_input += (f"\n\n[تنبيه آلي: الرسالة بأحرف لاتينية وغالباً كُتبت بكيبورد إنجليزي بالخطأ. "
                           f"بعد التصحيح: «{fixed}». إن كان مفهوماً اعتمده وعلّق بجملة خفيفة، وإلا تجاهله.]")

    # فحص النطاق (RDAP + DNS) فوراً عند وجود رابط، حتى بدون تقرير
    domain_report, steps = None, []
    domain = _extract_first_domain(text)
    if domain:
        try:
            domain_report = {"domain": domain,
                             "rdap": tools.lookup_domain_rdap(domain),
                             "dns": tools.lookup_public_dns(domain)}
            steps.append({"tool": "فحص النطاق الخارجي (RDAP + DNS)",
                          "detail": f"تم جلب السجلات التقنية للنطاق: {domain}"})
        except Exception as exc:
            domain_report = {"domain": domain, "error": type(exc).__name__}
            steps.append({"tool": "فحص النطاق الخارجي (RDAP + DNS)",
                          "detail": f"تعذر الاستعلام الخارجي للنطاق {domain}: {type(exc).__name__}"})
        analysis_input += (f"\n\n[نتيجة فحص تقني للنطاق {domain} (RDAP/DNS). اشرحها ببساطة ولا تجزم "
                           f"بالاحتيال من نتيجة واحدة]:\n{json.dumps(domain_report, ensure_ascii=False, default=str)[:3000]}")

    system = SYSTEM
    if memory:
        system += ("\n\nملخص ما سبق في هذه المحادثة (للاستمرارية، ولا تُعد أسئلة سبق الجواب عنها):\n"
                   + memory)

    try:
        analysis = llm.ask_json(system, history or [], analysis_input)
    except Exception as e:
        reason = type(e).__name__
        print("LLM error in analyze_node:", e)

    if not analysis or "case_type" not in analysis:
        analysis = _unavailable(text, reason)

    # كلمات الأزمة تُفحص على النص الأصلي وعلى النص المصحح
    check = (text or "") + " " + (fixed or "")
    if any(w in check for w in CRISIS_WORDS):
        analysis["is_crisis"] = True
    if analysis.get("is_crisis"):
        analysis["summary"] = CRISIS_TEXT
        analysis["immediate_steps"] = []
        analysis["next_question"] = ""
        analysis["family_message"] = ""

    steps.insert(0, {
        "tool": "تحليل المحادثة (Groq LLM)",
        "detail": f"التصنيف: {analysis.get('case_type')} - الخطورة: {analysis.get('severity')}"
    })
    return {"analysis": analysis, "ocr_cache": ocr_cache, "domain_report": domain_report, "steps": steps}


def _wants_report(text):
    t = text or ""
    if NEGATED_REPORT.search(t):
        return False
    return any(w in t for w in REPORT_WORDS)


def _report_ready(state):
    a = state["analysis"]
    clear = a.get("case_type") in ("ابتزاز", "تهديد", "نصب")
    return clear and (bool(a.get("report_ready")) or _wants_report(state.get("text", "")))


def route_after_analyze(state):
    a = state["analysis"]
    if a.get("is_crisis") or a.get("error"):
        return "end"
    # بوابة الموافقة لا تظهر إلا لما تنضج الحالة، مش مع كل رسالة
    return "tools" if _report_ready(state) else "end"


def tools_node(state):
    steps = list(state["steps"])
    ocr_cache = state.get("ocr_cache") or {}
    forensic = []

    for p in state.get("image_paths", []):
        with open(p, "rb") as f:
            data = f.read()
        ocr_text = ocr_cache.get(p)
        if ocr_text is None:
            ocr_text = tools.extract_text_from_image(p)
        item = {
            "file": os.path.basename(p),
            "sha256": tools.compute_sha256(data),
            "ocr": ocr_text
        }
        forensic.append(item)
        steps.append({
            "tool": "بصمة SHA-256 + قراءة النص (OCR)",
            "detail": f"{item['file']}: {item['sha256'][:16]}..."
        })

    ident = state["analysis"].get("extracted_identifier")
    m = database.find_pattern(ident or "")
    scammer = {
        **m,
        "warning": (
            f"ورد هذا المعرّف في {m['count']} سجلات/بلاغات تجريبية. هذا تطابق غير متحقق منه ولا يثبت ارتكاب مخالفة."
            if m.get("found")
            else "لا يوجد سجل سابق مطابق في قاعدة البيانات التجريبية."
        ) if ident else "لم يُستخرج معرّف للحساب المذكور."
    }
    steps.append({"tool": "فحص قاعدة بيانات الأنماط", "detail": scammer["warning"]})

    domain_report = state.get("domain_report")

    steps.append({"tool": "تجهيز ملف الأدلة", "detail": "بانتظار موافقتك الصريحة قبل إنشاء الـ PDF"})
    return {"forensic": forensic, "scammer": scammer, "domain_report": domain_report, "steps": steps}
def human_approval_node(state):
    return {}


def route_after_approval(state):
    return "pdf" if state.get("approved") else "end"


def pdf_node(state):
    from datetime import datetime
    an = state["analysis"]
    hashes = [f["sha256"] for f in state.get("forensic", [])]
    case = {
        "case_id": datetime.now().strftime("%Y%m%d-%H%M%S"),
        "case_type": an.get("case_type"),
        "risk_level": an.get("severity"),
        "suspect_identifier": an.get("extracted_identifier"),
        "evidence_hash": "\n".join(hashes) or tools.compute_sha256(state.get("text", "").encode("utf-8")),
        "case_text": state.get("text", ""),
        "extracted_text": "\n".join(f["ocr"] for f in state.get("forensic", []) if f.get("ocr")),
        "immediate_steps": an.get("immediate_steps", []),
    }
    filename = tools.generate_cybercrime_pdf(case, output_dir=tools.REPORTS_DIR)

    try:
        evidence = [{"file": f["file"], "sha256": f["sha256"]} for f in state.get("forensic", [])]
        evidence.append({"pdf": filename})
        database.save_case(
            case["case_id"],
            case["case_type"] or "غير واضح",
            (an.get("evidence_summary") or an.get("summary") or "")[:500],
            case["suspect_identifier"],
            evidence,
        )
    except Exception as e:
        print("Failed to save case in DB:", e)

    path = os.path.join(tools.REPORTS_DIR, filename)
    steps = list(state["steps"]) + [{"tool": "توليد تقرير PDF", "detail": filename}]
    return {"pdf_path": path, "steps": steps}


g = StateGraph(State)
g.add_node("analyze", analyze_node)
g.add_node("tools", tools_node)
g.add_node("human_approval", human_approval_node)
g.add_node("pdf", pdf_node)
g.set_entry_point("analyze")
g.add_conditional_edges("analyze", route_after_analyze, {"end": END, "tools": "tools"})
g.add_edge("tools", "human_approval")
g.add_conditional_edges("human_approval", route_after_approval, {"pdf": "pdf", "end": END})
g.add_edge("pdf", END)
graph = g.compile(checkpointer=MemorySaver(), interrupt_before=["human_approval"])
