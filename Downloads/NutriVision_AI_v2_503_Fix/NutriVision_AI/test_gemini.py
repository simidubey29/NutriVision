"""
Safely test the Gemini API key stored in this project's .env file.
Usage:
  python test_gemini.py
  python test_gemini.py path\to\food_photo.jpg
The script never prints your API key.
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from PIL import Image

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
api_key = os.getenv("GEMINI_API_KEY", "").strip()

if not api_key or api_key == "your_gemini_api_key_here":
    print("GEMINI_TEST=NOT_CONFIGURED")
    print("Add your real key to the .env file as GEMINI_API_KEY=...")
    raise SystemExit(1)

try:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
        contents="Reply with exactly this text: GEMINI_OK"
    )
    answer = (response.text or "").strip()
    if not answer:
        print("GEMINI_TEST=FAILED")
        print("The API request returned no text. Check model access and API quota.")
        raise SystemExit(2)

    print("GEMINI_TEST=SUCCESS")
    print("Text API connection: working")
    print("Model response:", answer[:200])

    if len(sys.argv) > 1:
        image_path = Path(sys.argv[1]).expanduser()
        if not image_path.is_absolute():
            image_path = (Path.cwd() / image_path).resolve()
        if not image_path.is_file():
            print("VISION_TEST=SKIPPED")
            print("Image file not found:", image_path)
            raise SystemExit(3)

        with Image.open(image_path) as im:
            photo = im.convert("RGB")
        vision = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            contents=["Describe the visible food in this image in one short sentence.", photo]
        )
        vision_text = (vision.text or "").strip()
        if not vision_text:
            print("VISION_TEST=FAILED")
            print("The image request returned no text.")
            raise SystemExit(4)
        print("VISION_TEST=SUCCESS")
        print("Image understanding:", vision_text[:500])
    else:
        print("VISION_TEST=NOT_RUN")
        print("To test image understanding too, run: python test_gemini.py path\\to\\food_photo.jpg")

except Exception as exc:
    msg = str(exc).replace(api_key, "[REDACTED]")
    print("GEMINI_TEST=FAILED")
    print("Error type:", type(exc).__name__)
    print("Error details:", msg[:1200])
    print("Check that the key is valid, the Gemini API is enabled, the model is available, and quota is not exhausted.")
    raise SystemExit(2)
finally:
    try:
        client.close()
    except Exception:
        pass
