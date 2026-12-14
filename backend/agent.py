import re
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

import database
import llm
import tools

KB_MAP = {
    "q": "ض", "w": "ص", "e": "ث", "r": "ق", "t": "ف", "y": "غ", "u": "ع",
    "i": "ه", "o": "خ", "p": "ح", "[": "ج", "]": "د",
    "a": "ش", "s": "س", "d": "ي", "f": "ب", "g": "ل", "h": "ا", "j": "ت",
    "k": "ن", "l": "م", ";": "ك", "'": "ط",
    "z": "ئ", "x": "ء", "c": "ؤ", "v": "ر", "b": "لا", "n": "ى", "m": "ة",
    ",": "و", ".": "ز", "/": "ظ", "`": "ذ",
}

CRISIS_KEYWORDS = (
    "انتحار", "أنتحر", "انتحر", "أؤذي نفسي", "اؤذي نفسي", "أذي نفسي",
    "اقتل نفسي", "أقتل نفسي", "انهي حياتي", "أنهي حياتي", "بدي اموت", "بدي أموت",
    "خطر جسدي", "رح يقتلني", "بهدد يقتلني",
)

URL_REGEX = re.compile(r"(?:https?://)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?")


def fix_keyboard(text: str) -> Optional[str]:
    """تحويل النص المكتوب بكيبورد إنجليزي بالخطأ إلى حروف عربية"""
    t = (text or "").strip()
    if not t or re.search(r"[\u0600-\u06FF]", t):
        return None
    letters = re.findall(r"[A-Za-z]", t)
    if len(letters) < 3 or len(letters) / max(len(t.replace(" ", "")), 1) < 0.7:
        return None
    converted = "".join(KB_MAP.get(ch.lower(), ch) for ch in t)
    return converted if converted != t else None


class AgentState(TypedDict, total=False):
    text: str
    image_paths: List[str]
    conversation_history: List[Dict[str, str]]
    approved: bool
    extracted_text: str
    analysis: Dict[str, Any]
    forensic: List[Dict[str, Any]]
    scammer: Dict[str, Any]
    domain_report: Optional[Dict[str, Any]]
    pdf_path: Optional[str]
    case_id: Optional[str]
    steps: List[str]


def _build_crisis_reply() -> Dict[str, Any]:
    return {
        "case_type": "أزمة نفسية",
        "severity": "high",
        "is_crisis": True,
        "report_ready": False,
        "extracted_identifier": "",
        "summary": (
            "سلامتك أهم من أي شيء في الدنيا. أنا هون معك، لكن في اللحظات الصعبة هاي وجود شخص مختص "
            "جنبك ضروري جداً. اتصل فوراً على رقم الطوارئ الموحد في الأردن أو احكي مع شخص قريب بتوثق فيه."
        ),
        "immediate_steps": [
            "اتصل فوراً برقم الطوارئ الموحد في الأردن إذا كنت في خطر مباشر.",
            "تواصل حالاً مع شخص موثوق من عائلتك أو أصدقائك ليكون بجانبك.",
        ],
        "evidence_summary": "",
        "next_question": "هل أنت في مكان آمن الآن؟",
    }



def analyze_node(state: AgentState) -> Dict[str, Any]:
    raw_text = (state.get("text") or "").strip()
    image_paths = state.get("image_paths") or []
    steps = list(state.get("steps") or [])

    # استخراج النصوص من الصور المرفقة عبر OCR
    ocr_chunks = []
    for p in image_paths:
        try:
            txt = tools.extract_text_from_image(p)
            if txt:
                ocr_chunks.append(txt)
        except Exception:
            pass

    extracted_text = "\n".join(ocr_chunks)

    # فحص لوحة المفاتيح المقلوبة
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    last_user_line = lines[-1].replace("المستخدم:", "").strip() if lines else raw_text
    fixed = fix_keyboard(last_user_line)

    analysis_input = raw_text
    if fixed:
        analysis_input += (
            f'\n\n[تنبيه النظام: المستخدم كتب بكيبورد إنجليزي بالخطأ. النص المصحح: "{fixed}". '
            "تصرّف كأنه كتب النص المصحح، ولا تعرّف عن نفسك مرة ثانية بعد أول رد.]"
        )

    check_text = f"{raw_text} {fixed or ''}"

    if any(kw in check_text for kw in CRISIS_KEYWORDS):
        steps.append("تفعيل بروتوكول الطوارئ الفوري")
        return {
            "extracted_text": extracted_text,
            "analysis": _build_crisis_reply(),
            "steps": steps,
        }
    analysis = llm.analyze_case(
        analysis_input,
        extracted_ocr=extracted_text,
        conversation_history=state.get("conversation_history") or [],
    )

    print("AMAN ANALYSIS DEBUG:", analysis, flush=True)

    steps.append("تحليل السياق وتصنيف الحالة")

    return {
        "extracted_text": extracted_text,
        "analysis": analysis,
        "steps": steps,
    }
  
def _report_ready(analysis: Dict[str, Any], state: AgentState) -> bool:
    cyber_cases = ("ابتزاز إلكتروني", "تهديد", "نصب واحتيال")
    has_source = bool((state.get("text") or "").strip()) or bool(state.get("image_paths"))

    return (
        bool(analysis.get("report_ready"))
        and analysis.get("case_type") in cyber_cases
        and has_source
    )



def route_after_analyze(state: AgentState) -> str:
    analysis = state.get("analysis") or {}

    if analysis.get("error"):
        return "end"

    cyber_cases = ("ابتزاز إلكتروني", "تهديد", "نصب واحتيال")

    if analysis.get("is_crisis") and analysis.get("case_type") not in cyber_cases:
        return "end"

    return "tools" if _report_ready(analysis, state) else "end"


def tools_node(state: AgentState) -> Dict[str, Any]:
    text = state.get("text") or ""
    image_paths = state.get("image_paths") or []
    analysis = state.get("analysis") or {}
    steps = list(state.get("steps") or [])

    # 1. بصمة التوثيق الجنائي SHA-256 للملفات أو النص
    forensic = []
    if image_paths:
        for p in image_paths:
            try:
                with open(p, "rb") as f:
                    digest = tools.compute_sha256(f.read())
                forensic.append({"file": p, "sha256": digest})
            except Exception:
                pass
    else:
        forensic.append({"source": "conversation_text", "sha256": tools.compute_sha256(text.encode("utf-8"))})
    steps.append("حساب بصمة السلامة الرقمية SHA-256")

    # 2. مطابقة المعرّف مع قاعدة الأنماط التجريبية
    identifier = analysis.get("extracted_identifier") or ""
    scammer = {}
    if identifier and hasattr(database, "check_identifier"):
        try:
            scammer = database.check_identifier(identifier) or {}
        except Exception:
            scammer = {}

    # 3. فحص النطاقات الخارجية عبر RDAP + Google DNS عند وجود رابط
    domain_report = None
    match = URL_REGEX.search(text)
    if match:
        candidate = match.group(0)
        try:
            rdap_res = tools.lookup_domain_rdap(candidate)
            dns_res = tools.lookup_public_dns(candidate)
            domain_report = {"rdap": rdap_res, "dns": dns_res}
            steps.append(f"فحص النطاق خارجياً عبر RDAP و DNS ({rdap_res.get('domain')})")
        except Exception as e:
            domain_report = {"error": str(e)}

    return {
        "forensic": forensic,
        "scammer": scammer,
        "domain_report": domain_report,
        "steps": steps,
    }


def human_approval_node(state: AgentState) -> Dict[str, Any]:
    return {}


def route_after_approval(state: AgentState) -> str:
    return "pdf" if state.get("approved") else "end"


def pdf_node(state: AgentState) -> Dict[str, Any]:
    analysis = state.get("analysis") or {}
    forensic = state.get("forensic") or []
    steps = list(state.get("steps") or [])

    primary_hash = forensic[0].get("sha256") if forensic else tools.compute_sha256((state.get("text") or "").encode("utf-8"))
    case_payload = {
        "case_type": analysis.get("case_type"),
        "risk_level": analysis.get("severity"),
        "suspect_identifier": analysis.get("extracted_identifier"),
        "evidence_hash": primary_hash,
        "case_text": analysis.get("evidence_summary") or state.get("text"),
        "extracted_text": state.get("extracted_text"),
        "immediate_steps": analysis.get("immediate_steps") or [],
    }

    filename = tools.generate_cybercrime_pdf(case_payload)
    pdf_full_path = f"{tools.REPORTS_DIR}/{filename}"
    steps.append("توليد تقرير الأدلة الرقمية PDF بعد الموافقة البشرية")

    return {
        "pdf_path": pdf_full_path,
        "steps": steps,
    }


workflow = StateGraph(AgentState)
workflow.add_node("analyze", analyze_node)
workflow.add_node("tools", tools_node)
workflow.add_node("human_approval", human_approval_node)
workflow.add_node("pdf", pdf_node)

workflow.set_entry_point("analyze")
workflow.add_conditional_edges("analyze", route_after_analyze, {"tools": "tools", "end": END})
workflow.add_edge("tools", "human_approval")
workflow.add_conditional_edges("human_approval", route_after_approval, {"pdf": "pdf", "end": END})
workflow.add_edge("pdf", END)

memory = MemorySaver()
graph = workflow.compile(checkpointer=memory, interrupt_before=["human_approval"])

