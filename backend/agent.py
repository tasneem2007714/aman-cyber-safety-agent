import os
import re
from typing import TypedDict, List
from urllib.parse import urlparse
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
import tools, database, llm

load_dotenv()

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

CRISIS_WORDS = ("انتحر", "أنتحر", "أموت", "اموت", "أنهي حياتي", "انهي حياتي", "أذي نفسي", "اذي نفسي")


class State(TypedDict, total=False):
    text: str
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
    """لا نتائج مزيّفة: إذا فشل الذكاء الاصطناعي نرجّع حالة خطأ صريحة."""
    crisis = any(w in text for w in CRISIS_WORDS)
    return {
        "error": True,
        "is_crisis": crisis,
        "case_type": "غير واضح",
        "severity": "unknown",
        "summary": "تعذّر التحليل الذكي بسبب خلل بالاتصال: " + reason,
        "red_flags": [],
        "immediate_steps": [],
        "family_message": "",
        "extracted_identifier": None,
        "timeline": []
    }
def analyze_node(state):
    text, imgs = state.get("text", ""), state.get("image_paths", [])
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

    try:
        analysis = llm.ask_json(SYSTEM, [], analysis_input)
    except Exception as e:
        reason = type(e).__name__
        print("LLM error in analyze_node:", e)

    if not analysis or "case_type" not in analysis:
        analysis = _unavailable(text, reason)

    if any(w in text for w in CRISIS_WORDS):
        analysis["is_crisis"] = True

    steps = [{
        "tool": "تحليل المحادثة (Groq LLM)",
        "detail": f"التصنيف: {analysis.get('case_type')} - الخطورة: {analysis.get('severity')}"
    }]
    return {"analysis": analysis, "ocr_cache": ocr_cache, "steps": steps}


def route_after_analyze(state):
    return "end" if (state["analysis"].get("is_crisis") or state["analysis"].get("error")) else "tools"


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

    domain_report = None
    domain = _extract_first_domain(state.get("text", ""))
    if domain:
        try:
            rdap_res = tools.lookup_domain_rdap(domain)
            dns_res = tools.lookup_public_dns(domain)
            domain_report = {"domain": domain, "rdap": rdap_res, "dns": dns_res}
            steps.append({
                "tool": "فحص النطاق الخارجي (RDAP + DNS)",
                "detail": f"تم جلب السجلات التقنية للنطاق: {domain}"
            })
        except Exception as exc:
            steps.append({
                "tool": "فحص النطاق الخارجي (RDAP + DNS)",
                "detail": f"تعذر الاستعلام الخارجي للنطاق {domain}: {type(exc).__name__}"
            })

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
        database.save_case({
            "case_id": case["case_id"],
            "case_type": case["case_type"] or "غير واضح",
            "risk_level": case["risk_level"] or "low",
            "suspect_identifier": case["suspect_identifier"],
            "evidence_hash": case["evidence_hash"],
            "pdf_filename": filename,
        })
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
