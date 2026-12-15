import hashlib
import os
import re
from datetime import datetime
from urllib.parse import urlparse

import requests
from fpdf import FPDF
from PIL import Image
import pytesseract

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_BIDI = True
except ImportError:
    HAS_BIDI = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
FONT_PATH = os.path.join(BASE_DIR, "fonts", "Amiri-Regular.ttf")


def _ar(text: str) -> str:
    s = str(text or "")
    if HAS_BIDI and any("\u0600" <= ch <= "\u06FF" for ch in s):
        return get_display(arabic_reshaper.reshape(s))
    return s


def compute_sha256(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()


def extract_text_from_image(image_path: str) -> str:
    if not image_path or not os.path.exists(image_path):
        return ""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang="ara+eng")
        return text.strip()
    except Exception as e:
        print("OCR skipped or unavailable:", e)
        return ""


def _clean_domain(raw_domain: str) -> str:
    value = (raw_domain or "").strip().lower()
    if not value:
        raise ValueError("يرجى إدخال اسم نطاق صالح.")
    if "://" not in value:
        value = "https://" + value
    parsed = urlparse(value)
    host = (parsed.hostname or "").strip(".")
    if not host or "." not in host or not re.match(r"^[a-z0-9.-]+$", host):
        raise ValueError("صيغة اسم النطاق غير صحيحة.")
    if host in {"localhost", "127.0.0.1"} or host.endswith(".local"):
        raise ValueError("لا يمكن فحص النطاقات المحلية.")
    return host


def lookup_domain_rdap(raw_domain: str) -> dict:
    domain = _clean_domain(raw_domain)
    url = "https://rdap.org" + "/domain/" + domain
    resp = requests.get(url, timeout=10, headers={"Accept": "application/rdap+json"})
    if resp.status_code == 404:
        return {"domain": domain, "found": False, "note": "لم يُعثر على سجل RDAP عام لهذا النطاق."}
    resp.raise_for_status()
    data = resp.json()

    events = {}
    for ev in data.get("events", []):
        action = ev.get("eventAction")
        date = ev.get("eventDate")
        if action and date:
            events[action] = date

    nameservers = [
        ns.get("ldhName") for ns in data.get("nameservers", []) if ns.get("ldhName")
    ]
    return {
        "domain": domain,
        "found": True,
        "status": data.get("status", []),
        "events": events,
        "nameservers": nameservers[:6],
        "source": "rdap.org",
    }


def lookup_public_dns(raw_domain: str) -> dict:
    domain = _clean_domain(raw_domain)
    records = {}
    for rtype in ("A", "MX"):
        resp = requests.get(
            "https://dns.google" + "/resolve",
            params={"name": domain, "type": rtype},
            timeout=8,
        )
        resp.raise_for_status()
        payload = resp.json()
        answers = [ans.get("data") for ans in payload.get("Answer", []) if ans.get("data")]
        records[rtype] = answers
    return {"domain": domain, "records": records, "source": "dns.google"}


def generate_cybercrime_pdf(case_data: dict, output_dir: str = REPORTS_DIR) -> str:
    os.makedirs(output_dir, exist_ok=True)
    case_id = case_data.get("case_id") or datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"Aman_Report_{case_id}.pdf"
    filepath = os.path.join(output_dir, filename)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()

    use_arabic_font = os.path.exists(FONT_PATH)
    if use_arabic_font:
        pdf.add_font("Amiri", "", FONT_PATH)
        pdf.set_font("Amiri", size=16)
    else:
        pdf.set_font("Helvetica", size=14)

    pdf.set_fill_color(15, 23, 42)
    pdf.set_text_color(255, 255, 255)
    header_txt = _ar("منصة أمان (AMAN) - تقرير توثيق الأدلة الرقمية") if use_arabic_font else f"AMAN - Digital Evidence Report ({case_id})"
    pdf.cell(0, 14, text=header_txt, new_x="LMARGIN", new_y="NEXT", align="C", fill=True)
    pdf.ln(6)

    pdf.set_text_color(15, 23, 42)
    if use_arabic_font:
        pdf.set_font("Amiri", size=12)
        rows = [
            ("رقم الملف المرجعي", str(case_id)),
            ("تاريخ ووقت التوثيق", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("تصنيف الواقعة", str(case_data.get("case_type") or "غير محدد")),
            ("مستوى الخطورة", str(case_data.get("risk_level") or "غير محدد")),
            ("معرّف الحساب / الرقم المشتبه به", str(case_data.get("suspect_identifier") or "لم يُذكر")),
            ("بصمة السلامة الجنائية (SHA-256)", str(case_data.get("evidence_hash") or "غير متوفر")),
        ]
        for label, val in rows:
            pdf.set_fill_color(241, 245, 249)
            pdf.multi_cell(0, 9, text=_ar(f"{label}: {val}"), new_x="LMARGIN", new_y="NEXT", align="R", fill=True)
            pdf.ln(2)

        pdf.ln(3)
        pdf.set_font("Amiri", size=13)
        pdf.cell(0, 9, text=_ar("أولاً: ملخص إفادة صاحب العلاقة وتفاصيل الواقعة"), new_x="LMARGIN", new_y="NEXT", align="R")
        pdf.set_font("Amiri", size=11)
        pdf.multi_cell(0, 8, text=_ar(case_data.get("case_text") or "لا يوجد نص"), new_x="LMARGIN", new_y="NEXT", align="R")

        extracted = str(case_data.get("extracted_text") or "").strip()
        if extracted:
            pdf.ln(3)
            pdf.set_font("Amiri", size=13)
            pdf.cell(0, 9, text=_ar("ثانياً: النصوص المستخرجة آلياً من المرفقات (OCR)"), new_x="LMARGIN", new_y="NEXT", align="R")
            pdf.set_font("Amiri", size=11)
            pdf.multi_cell(0, 8, text=_ar(extracted), new_x="LMARGIN", new_y="NEXT", align="R")

        steps = case_data.get("immediate_steps") or []
        if steps:
            pdf.ln(3)
            pdf.set_font("Amiri", size=13)
            pdf.cell(0, 9, text=_ar("ثالثاً: توصيات الحماية الفورية"), new_x="LMARGIN", new_y="NEXT", align="R")
            pdf.set_font("Amiri", size=11)
            for idx, step in enumerate(steps, 1):
                pdf.multi_cell(0, 8, text=_ar(f"{idx}. {step}"), new_x="LMARGIN", new_y="NEXT", align="R")

        pdf.ln(6)
        pdf.set_text_color(100, 116, 139)
        pdf.set_font("Amiri", size=10)
        disclaimer = (
            "إقرار وتنويه: أُعدّ هذا المستند بناءً على طلب وموافقة المستخدم لتنظيم الأدلة وحفظ بصمتها الرقمية، "
            "ولا يُعد بلاغاً رسمياً إلا بعد تقديمه شخصياً لوحدة الجرائم الإلكترونية في الأردن (رقم الطوارئ الموحد)."
        )
        pdf.multi_cell(0, 7, text=_ar(disclaimer), new_x="LMARGIN", new_y="NEXT", align="R")
    else:
        pdf.set_font("Helvetica", size=11)
        safe_txt = lambda s: str(s or "N/A").encode("latin-1", "replace").decode("latin-1")
        rows = [
            ("Case ID", case_id),
            ("Timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Case Type", safe_txt(case_data.get("case_type"))),
            ("Risk Level", safe_txt(case_data.get("risk_level"))),
            ("Suspect Identifier", safe_txt(case_data.get("suspect_identifier"))),
            ("Evidence SHA-256", safe_txt(case_data.get("evidence_hash"))),
            ("Incident Summary", safe_txt(case_data.get("case_text"))),
        ]
        for label, val in rows:
            pdf.set_fill_color(241, 245, 249)
            pdf.multi_cell(0, 8, text=f"{label}: {val}", new_x="LMARGIN", new_y="NEXT", fill=True)
            pdf.ln(2)
        pdf.ln(4)
        pdf.multi_cell(
            0, 7,
            text="Note: Draft digital evidence report generated with user consent. Contact Jordan Emergency Services / Cybercrime Unit for official filing.",
            new_x="LMARGIN", new_y="NEXT"
        )

    pdf.output(filepath)
    return filename
def check_google_safe_browsing(raw_url):
    api_key = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY")

    if not api_key:
        return {
            "status": "unavailable",
            "message": "مفتاح فحص Google غير مضبوط."
        }

    url = str(raw_url).strip()

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("رابط غير صالح.")

    endpoint = "https://safebrowsing.googleapis.com/v4/threatMatches:find"

    payload = {
        "client": {
            "clientId": "aman-cyber-safety",
            "clientVersion": "2.0"
        },
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION"
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [
                {"url": url}
            ]
        }
    }

    try:
        response = requests.post(
            endpoint,
            params={"key": api_key},
            json=payload,
            timeout=15
        )

        print("GOOGLE SAFE BROWSING STATUS:", response.status_code)

        response.raise_for_status()
        data = response.json()

        threats = data.get("matches", [])

        return {
            "status": "checked",
            "is_threat": bool(threats),
            "threats": threats,
            "message": (
                "تم العثور على تهديد محتمل لهذا الرابط."
                if threats else
                "لم يعثر Google على تهديد معروف لهذا الرابط."
            ),
            "source": "Google Safe Browsing"
        }

    except requests.RequestException as e:
        print("GOOGLE SAFE BROWSING ERROR:", str(e))
        return {
            "status": "unavailable",
            "message": "تعذر الاتصال بخدمة Google Safe Browsing حالياً."
        }

    except ValueError as e:
        print("GOOGLE SAFE BROWSING RESPONSE ERROR:", str(e))
        return {
            "status": "unavailable",
            "message": "تعذر قراءة نتيجة فحص Google حالياً."
        }


