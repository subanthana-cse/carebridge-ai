import os, urllib.request, urllib.error
from dotenv import load_dotenv

load_dotenv()
k = os.getenv("GEMINI_API_KEY", "")
print("first 3:", repr(k[:3]), "| length:", len(k), "| has space or quote:", any(c in k for c in " \"'"))

# Test 1: plain REST call with the key in a header
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models",
                             headers={"x-goog-api-key": k})
try:
    r = urllib.request.urlopen(req)
    print("REST test: KEY WORKS", r.status)
except urllib.error.HTTPError as e:
    print("REST test: rejected, code", e.code, e.read()[:150])
except Exception as e:
    print("REST test: network problem", e)

# Test 2: the same SDK call the app uses
try:
    from google import genai
    c = genai.Client(api_key=k)
    out = c.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents="Say hi in one word")
    print("SDK test: WORKS ->", out.text.strip())
except Exception as e:
    print("SDK test: failed ->", str(e)[:200])