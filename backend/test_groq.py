import os
from dotenv import load_dotenv
here = os.path.dirname(os.path.abspath(__file__))
for n in (".env", "env", "keys.env", "env.txt"):
    p = os.path.join(here, n)
    if os.path.exists(p):
        load_dotenv(p, override=True); print("قرأت المفتاح من:", n); break
key = os.getenv("GROQ_API_KEY", "")
print("المفتاح موجود؟", bool(key), "| يبدأ بـ gsk_ ؟", key.startswith("gsk_"), "| طوله:", len(key))
from groq import Groq
c = Groq(api_key=key.strip())
try:
    ids = [m.id for m in c.models.list().data]
    print("\nالموديلات المتاحة:\n", "\n".join(ids))
except Exception as e:
    print("\n❌ فشل جلب الموديلات:", type(e).__name__, e); ids = []
for mdl in ["llama-3.3-70b-versatile", "openai/gpt-oss-20b", "llama-3.1-8b-instant"] + ids[:3]:
    try:
        r = c.chat.completions.create(model=mdl, messages=[{"role": "user", "content": "قل مرحبا بجملة وحدة"}])
        print("\n✅ اشتغل مع:", mdl, "->", r.choices[0].message.content); break
    except Exception as e:
        print("❌", mdl, "->", type(e).__name__, str(e)[:200])
