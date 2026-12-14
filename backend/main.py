import os
import uuid
import shutil
from typing import List, Optional, Dict

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

import agent
import tools
import database
from auth import router as auth_router

load_dotenv()

app = FastAPI(
    title="Aman - أمان API",
    description="الواجهة البرمجية لوكيل الحماية الرقمية ومكافحة الابتزاز الإلكتروني في الأردن",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(tools.REPORTS_DIR, exist_ok=True)

database.init_db()

CHAT_SESSIONS: Dict[str, List[dict]] = {}

def get_session_history(session_id: str):
    if not session_id:
        return []

    history = database.load_history(session_id)
    CHAT_SESSIONS[session_id] = history
    return history


def save_session_history(session_id: str, history):
    if not session_id:
        return

    CHAT_SESSIONS[session_id] = history
    database.save_history(session_id, history)
EXPLICIT_REPORT_WORDS = (
    "تقرير", "ملف ادلة", "ملف أدلة", "توثيق", "pdf", "جهز التقرير", "اعمل تقرير"
)


def _should_offer_report(user_text: str, analysis: dict, has_files: bool, history_len: int) -> bool:
    if analysis.get("error"):
        return False

    text_lower = (user_text or "").lower()

    if any(w in text_lower for w in EXPLICIT_REPORT_WORDS) or has_files:
        return True

    severity = str(analysis.get("severity") or "").lower()
    has_identifier = bool(analysis.get("extracted_identifier"))

    if analysis.get("is_crisis"):
        return True

    if history_len >= 2 and (
        severity in {"high", "medium", "critical"} or has_identifier
    ):
        return True

    return False


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/chat/history/{session_id}")
def get_chat_history(session_id: str):
    return {"messages": get_session_history(session_id)}


async def _run_agent_pipeline(
    user_text: str,
    files: Optional[List[UploadFile]] = None,
    session_id: Optional[str] = None,
):
    tid = str(uuid.uuid4())
    saved_paths = []

    if files:
        for f in files:
            if not f.filename:
                continue

            ext = os.path.splitext(f.filename)[1]
            safe_name = f"{tid}_{uuid.uuid4().hex[:8]}{ext}"
            dest = os.path.join(UPLOADS_DIR, safe_name)

            with open(dest, "wb") as buffer:
                shutil.copyfileobj(f.file, buffer)

            saved_paths.append(dest)

    # استرجاع المحادثة السابقة
    prior_msgs = get_session_history(session_id) if session_id else []

    config = {"configurable": {"thread_id": tid}}

    initial_state = {
        "text": user_text,
        "image_paths": saved_paths,
        "conversation_history": [
            {
                "role": m["role"],
                "content": m["content"]
            }
            for m in prior_msgs
            if m.get("role") in ("user", "assistant")
            and m.get("content")
        ],
        "approved": False,
    }

    try:
        result = agent.graph.invoke(initial_state, config=config)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في تشغيل الوكيل: {str(e)}"
        )

    snapshot = agent.graph.get_state(config)
    graph_paused = "human_approval" in (snapshot.next or ())

    analysis = result.get("analysis", {})
    is_crisis = bool(analysis.get("is_crisis"))

    offer_report = graph_paused and _should_offer_report(
        user_text, analysis, bool(saved_paths), len(prior_msgs)
    )

    parts = []

    summary = str(analysis.get("summary") or "").strip()
    steps = analysis.get("immediate_steps") or []
    next_question = str(analysis.get("next_question") or "").strip()

    # الرد الأساسي
    if summary:
        parts.append(summary)

    # نعرض الخطوات فقط إذا لم يُرجع النموذج رداً طبيعياً
    elif steps:
        parts.extend(
            f"• {str(step).strip()}"
            for step in steps
            if str(step).strip()
        )

    # نضيف سؤال المتابعة فقط إذا لم يكن الرد يحتوي سؤالاً
    if (
        next_question
        and next_question not in summary
        and "؟" not in summary
        and "?" not in summary
    ):
        parts.append(next_question)

    # عرض التقرير مرة واحدة فقط
    report_message = (
        "إذا بتحبي، بنقدر نجهز تقرير يوثق اللي صار، "
        "وبنستأذنك قبل إنشائه."
    )

    if offer_report and report_message not in summary:
        parts.append(report_message)

    reply_text = "\n\n".join(parts).strip() or (
        "أهلاً فيك 💙 احكيلي شو اللي صار معك؟"
    )

    # حفظ المحادثة في قاعدة البيانات
    if session_id:
        updated_history = prior_msgs + [
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": reply_text},
        ]
        save_session_history(session_id, updated_history)

    return {
        "thread_id": tid,
        "reply": reply_text,
        "crisis": is_crisis,
        "approval": {
            "thread_id": tid,
            "summary": analysis.get("evidence_summary")
            or analysis.get("case_type")
        } if offer_report else None,
        "awaiting_approval": offer_report,
        "waiting_approval": offer_report,
        "analysis": analysis,
        "forensic": result.get("forensic", []),
        "scammer": result.get("scammer", {}),
        "domain_report": result.get("domain_report"),
        "steps": result.get("steps", []),
        "pdf_url": None,
    }



@app.post("/chat")
async def chat_endpoint(
    message: str = Form(""),
    text: str = Form(""),
    session_id: Optional[str] = Form(None),
    files: Optional[List[UploadFile]] = File(None),
):
    actual_text = (message or text).strip()
    return await _run_agent_pipeline(user_text=actual_text, files=files, session_id=session_id)

@app.post("/analyze")
async def analyze_endpoint(
    text: str = Form(""),
    files: Optional[List[UploadFile]] = File(None),
):
    return await _run_agent_pipeline(user_text=text.strip(), files=files, session_id=None)

@app.post("/approve")
async def approve_endpoint(
    thread_id: str = Form(...),
    approved: bool = Form(True),
):
    try:
        config = {"configurable": {"thread_id": thread_id}}
        snapshot = agent.graph.get_state(config)
        if not snapshot or not snapshot.values:
            raise HTTPException(status_code=404, detail="الجلسة غير موجودة أو انتهت صلاحيتها.")

        agent.graph.update_state(config, {"approved": approved})
        result = agent.graph.invoke(None, config=config)

        pdf_path = result.get("pdf_path")
        pdf_url = None
        if pdf_path and os.path.exists(pdf_path):
            pdf_url = f"/reports/{os.path.basename(pdf_path)}"

        return {
            "thread_id": thread_id,
            "approved": approved,
            "analysis": result.get("analysis", {}),
            "steps": result.get("steps", []),
            "pdf_url": pdf_url,
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"خطأ أثناء توليد التقرير: {str(e)}")


@app.post("/api/check-url")
async def domain_check(domain: str = Form(...), consent: bool = Form(True)):
    if not consent:
        raise HTTPException(
            status_code=400,
            detail="يجب الموافقة على إجراء الفحص الخارجي."
        )

    try:
        rdap_data = tools.lookup_domain_rdap(domain)
        dns_data = tools.lookup_public_dns(domain)

        try:
            safe_browsing_data = tools.check_google_safe_browsing(domain)
        except Exception:
            safe_browsing_data = {
                "status": "unavailable",
                "message": "تعذر إكمال فحص Google حالياً."
            }

        return {
            "domain": domain,
            "rdap": rdap_data,
            "dns": dns_data,
            "safe_browsing": safe_browsing_data
        }

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"تعذر الاتصال بخدمة الفحص الخارجي: {str(e)}"
        )


@app.post("/check-url")
async def check_url_alias(domain: str = Form(...), consent: bool = Form(True)):
    return await domain_check(domain=domain, consent=consent)

@app.get("/cases")
def get_cases():
    items = []
    if os.path.exists(tools.REPORTS_DIR):
        for fname in sorted(os.listdir(tools.REPORTS_DIR), reverse=True):
            if fname.lower().endswith(".pdf"):
                case_id = fname.replace("Aman_Report_", "").replace(".pdf", "")
                items.append({
                    "case_id": case_id,
                    "case_type": "تقرير أدلة رقمية موثّق",
                    "risk_level": "high",
                    "suspect_identifier": "موثّق داخل التقرير",
                    "evidence_hash": None,
                    "pdf_filename": fname,
                })
    return {"cases": items}

@app.get("/reports/{filename}")
def download_report(filename: str):
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(tools.REPORTS_DIR, safe_filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="ملف التقرير غير موجود.")
    return FileResponse(filepath, media_type="application/pdf", filename=safe_filename)

# ربط الواجهة الأمامية (React build) لتعمل على نفس الرابط الموحد
FRONTEND_DIST = os.path.join(os.path.dirname(BASE_DIR), "frontend", "dist")

if os.path.exists(FRONTEND_DIST):
    assets_dir = os.path.join(FRONTEND_DIST, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        file_path = os.path.join(FRONTEND_DIST, full_path)
        if full_path and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
else:
    @app.get("/")
    def root():
        return {"status": "online", "service": "Aman Cyber-Safety Agent API"}
