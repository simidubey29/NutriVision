
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Load API key from .env
project_dir = Path(__file__).resolve().parent
load_dotenv(project_dir / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("GEMINI_TEST=FAILED")
    print("GEMINI_API_KEY not found in .env")
    raise SystemExit(1)

try:
    client = genai.Client(api_key=api_key)

    print("Testing Gemini connection...")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Reply with exactly: GEMINI_OK"
    )

    print("GEMINI_TEST=SUCCESS")
    print("Text API connection: working")
    print("Model response:", response.text)

except Exception as e:
    print("GEMINI_TEST=FAILED")
    print(type(e).__name__, ":", e)
    raise SystemExit(1)
