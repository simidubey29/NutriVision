
import os
import json
import re
import math
import time

from dotenv import load_dotenv
from google import genai


# =========================================================
# 1. ENVIRONMENT CONFIGURATION
# =========================================================

load_dotenv()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash"
).strip()


# =========================================================
# 2. FOOD NUTRITION DATABASE
# Values are approximate per 100 grams.
# =========================================================

FOOD_CATALOG = {
    "rice": {
        "calories": 130,
        "protein_g": 2.7,
        "carbs_g": 28,
        "fat_g": 0.3,
        "fiber_g": 0.4,
        "sugar_g": 0.1
    },
    "roti": {
        "calories": 297,
        "protein_g": 9.8,
        "carbs_g": 55,
        "fat_g": 3.7,
        "fiber_g": 8
    },
    "chapati": {
        "calories": 297,
        "protein_g": 9.8,
        "carbs_g": 55,
        "fat_g": 3.7,
        "fiber_g": 8
    },
    "dal": {
        "calories": 116,
        "protein_g": 9,
        "carbs_g": 20,
        "fat_g": 0.4,
        "fiber_g": 7.9
    },
    "paneer": {
        "calories": 265,
        "protein_g": 18.3,
        "carbs_g": 1.2,
        "fat_g": 20.8,
        "fiber_g": 0
    },
    "boiled egg": {
        "calories": 155,
        "protein_g": 13,
        "carbs_g": 1.1,
        "fat_g": 11,
        "fiber_g": 0
    },
    "egg": {
        "calories": 155,
        "protein_g": 13,
        "carbs_g": 1.1,
        "fat_g": 11,
        "fiber_g": 0
    },
    "chicken": {
        "calories": 165,
        "protein_g": 31,
        "carbs_g": 0,
        "fat_g": 3.6,
        "fiber_g": 0
    },
    "banana": {
        "calories": 89,
        "protein_g": 1.1,
        "carbs_g": 22.8,
        "fat_g": 0.3,
        "fiber_g": 2.6,
        "sugar_g": 12.2
    },
    "apple": {
        "calories": 52,
        "protein_g": 0.3,
        "carbs_g": 13.8,
        "fat_g": 0.2,
        "fiber_g": 2.4,
        "sugar_g": 10.4
    },
    "milk": {
        "calories": 61,
        "protein_g": 3.2,
        "carbs_g": 4.8,
        "fat_g": 3.3,
        "fiber_g": 0,
        "sugar_g": 5
    },
    "oats": {
        "calories": 389,
        "protein_g": 16.9,
        "carbs_g": 66.3,
        "fat_g": 6.9,
        "fiber_g": 10.6
    },
    "potato": {
        "calories": 87,
        "protein_g": 1.9,
        "carbs_g": 20.1,
        "fat_g": 0.1,
        "fiber_g": 1.8
    },
    "curd": {
        "calories": 98,
        "protein_g": 11,
        "carbs_g": 3.4,
        "fat_g": 4.3,
        "fiber_g": 0
    },
    "broccoli": {
        "calories": 34,
        "protein_g": 2.8,
        "carbs_g": 6.6,
        "fat_g": 0.4,
        "fiber_g": 2.6
    }
}


# =========================================================
# 3. GEMINI CLIENT
# =========================================================

def get_gemini_client(api_key):
    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Check your .env file."
        )

    api_key = api_key.strip()

    if not api_key:
        raise ValueError("Gemini API key cannot be empty.")

    return genai.Client(api_key=api_key)


# =========================================================
# 4. JSON RESPONSE PARSER
# =========================================================

def parse_json_response(response):

    response_text = getattr(response, "text", None)

    if not response_text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    response_text = response_text.strip()

    # Remove Markdown JSON code fences if present.
    response_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        response_text,
        flags=re.IGNORECASE
    )

    response_text = re.sub(
        r"\s*```$",
        "",
        response_text
    )

    try:
        return json.loads(response_text)

    except json.JSONDecodeError:

        # Try extracting JSON object from surrounding text.
        match = re.search(
            r"\{.*\}",
            response_text,
            flags=re.DOTALL
        )

        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        raise ValueError(
            "Gemini returned invalid JSON. "
            "Please try again."
        )


# =========================================================
# 5. NUMBER VALIDATION
# =========================================================

def safe_number(value, minimum=0, maximum=100000):

    try:
        number = float(value)

        if not math.isfinite(number):
            return 0

        return max(minimum, min(number, maximum))

    except (ValueError, TypeError):
        return 0


# =========================================================
# 6. GEMINI ERROR HANDLER
# =========================================================

def get_error_message(error):

    error_text = str(error).lower()

    if "429" in error_text or "resource_exhausted" in error_text:
        return (
            "Gemini API quota or rate limit exceeded. "
            "Check your Google AI Studio quota and billing."
        )

    if "503" in error_text or "unavailable" in error_text:
        return (
            "Gemini server is temporarily unavailable. "
            "Please wait a little and try again."
        )

    if "504" in error_text or "deadline" in error_text:
        return (
            "Gemini request timed out. "
            "Please try again."
        )

    if "403" in error_text or "permission_denied" in error_text:
        return (
            "Gemini access denied. Check your API key, "
            "project permissions and model access."
        )

    if "401" in error_text or "unauthenticated" in error_text:
        return (
            "Gemini API authentication failed. "
            "Check your API key."
        )

    if "404" in error_text or "not_found" in error_text:
        return (
            f"Gemini model '{GEMINI_MODEL}' was not found "
            "or is unavailable to your project. "
            "Check the model name and API access."
        )

    return f"Gemini API error: {str(error)}"


# =========================================================
# 7. FOOD CATALOG NUTRITION ESTIMATION
# =========================================================

def estimate_from_catalog(food_name, grams):

    if not food_name:
        raise ValueError("Please provide a food name.")

    food_name = food_name.lower().strip()

    grams = safe_number(
        grams,
        minimum=1,
        maximum=10000
    )

    if food_name not in FOOD_CATALOG:
        raise ValueError(
            f"'{food_name}' is not available in the food catalog."
        )

    food_data = FOOD_CATALOG[food_name]

    multiplier = grams / 100

    result = {
        "food_name": food_name.title(),
        "estimated_weight_g": grams
    }

    for nutrient in [
        "calories",
        "protein_g",
        "carbs_g",
        "fat_g",
        "fiber_g",
        "sugar_g"
    ]:
        result[nutrient] = round(
            food_data.get(nutrient, 0) * multiplier,
            2
        )

    result["description"] = (
        f"Estimated nutrition for {grams} grams of {food_name}."
    )

    return result


# =========================================================
# 8. IMAGE-BASED FOOD ANALYSIS
# =========================================================

def analyze_with_gemini(image, api_key):

    client = get_gemini_client(api_key)

    prompt = """
    You are a food nutrition analysis assistant.

    Analyze the food visible in the uploaded image.

    Estimate:
    - Food name
    - Food weight in grams
    - Calories
    - Protein
    - Carbohydrates
    - Fat
    - Fiber
    - Sugar

    Return ONLY valid JSON using this exact structure:

    {
        "food_name": "Food name",
        "estimated_weight_g": 200,
        "calories": 250,
        "protein_g": 10,
        "carbs_g": 30,
        "fat_g": 8,
        "fiber_g": 4,
        "sugar_g": 5,
        "description": "Short food description"
    }

    Rules:
    1. Estimate portion size realistically.
    2. Use approximate nutrition values.
    3. Do not invent ingredients that cannot reasonably be identified.
    4. If multiple foods are visible, describe the main food.
    5. Return JSON only. No Markdown.
    """

    try:

        # Retry temporary server failures.
        for attempt in range(3):

            try:
                response = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=[
                        prompt,
                        image
                    ],
                    config={
                        "response_mime_type": "application/json",
                        "temperature": 0.2,
                        "max_output_tokens": 2048
                    }
                )

                result = parse_json_response(response)

                if not isinstance(result, dict):
                    raise ValueError(
                        "Gemini returned an invalid JSON object."
                    )

                result["food_name"] = str(
                    result.get("food_name", "Unknown Food")
                )

                result["estimated_weight_g"] = safe_number(
                    result.get("estimated_weight_g", 0),
                    0,
                    10000
                )

                for field in [
                    "calories",
                    "protein_g",
                    "carbs_g",
                    "fat_g",
                    "fiber_g",
                    "sugar_g"
                ]:
                    result[field] = safe_number(
                        result.get(field, 0),
                        0,
                        100000
                    )

                result["description"] = str(
                    result.get("description", "")
                )

                return result

            except Exception as error:

                error_text = str(error).lower()

                temporary_error = (
                    "503" in error_text
                    or "unavailable" in error_text
                    or "overloaded" in error_text
                    or "504" in error_text
                )

                if temporary_error and attempt < 2:
                    print(
                        f"Gemini temporarily unavailable. "
                        f"Retrying ({attempt + 1}/2)..."
                    )
                    time.sleep(2 * (attempt + 1))
                    continue

                raise

    except Exception as error:

        print("\n========== GEMINI IMAGE ANALYSIS ERROR ==========")
        print("Error Type:", type(error).__name__)
        print("Error Details:", repr(error))
        print("Model:", GEMINI_MODEL)
        print("=================================================\n")

        raise RuntimeError(
            get_error_message(error)
        ) from error


# =========================================================
# 9. AI MEAL IDEAS GENERATOR
# =========================================================

def generate_meal_ideas(
    api_key,
    ingredients,
    preference="Balanced"
):

    client = get_gemini_client(api_key)

    if isinstance(ingredients, str):
        ingredients_text = ingredients.strip()

    else:
        ingredients_text = ", ".join(
            str(item) for item in ingredients
        )

    if not ingredients_text:
        raise ValueError(
            "Please enter at least one ingredient."
        )

    prompt = f"""
    You are a professional meal planning assistant.

    Generate 3 practical meal ideas using these ingredients:

    {ingredients_text}

    Food preference: {preference}

    Return ONLY valid JSON in this format:

    {{
        "ideas": [
            {{
                "meal_name": "Meal name",
                "description": "Short description",
                "ingredients": ["ingredient 1", "ingredient 2"],
                "preparation": "Short preparation instructions",
                "calories": 300,
                "protein_g": 15,
                "carbs_g": 35,
                "fat_g": 10
            }}
        ]
    }}

    Provide exactly 3 meal ideas.
    Use realistic approximate nutrition values.
    Return JSON only.
    """

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.7,
                "max_output_tokens": 4096
            }
        )

        result = parse_json_response(response)

        if not isinstance(result, dict):
            raise ValueError(
                "Invalid meal ideas response."
            )

        ideas = result.get("ideas", [])

        if not isinstance(ideas, list):
            raise ValueError(
                "Gemini did not return a valid ideas list."
            )

        cleaned_ideas = []

        for idea in ideas:

            if not isinstance(idea, dict):
                continue

            cleaned_ideas.append({
                "meal_name": str(
                    idea.get("meal_name", "Meal")
                ),
                "description": str(
                    idea.get("description", "")
                ),
                "ingredients": idea.get(
                    "ingredients", []
                ),
                "preparation": str(
                    idea.get("preparation", "")
                ),
                "calories": safe_number(
                    idea.get("calories", 0)
                ),
                "protein_g": safe_number(
                    idea.get("protein_g", 0)
                ),
                "carbs_g": safe_number(
                    idea.get("carbs_g", 0)
                ),
                "fat_g": safe_number(
                    idea.get("fat_g", 0)
                )
            })

        return {
            "ideas": cleaned_ideas
        }

    except Exception as error:

        print("\n========== GEMINI MEAL IDEAS ERROR ==========")
        print("Error Type:", type(error).__name__)
        print("Error Details:", repr(error))
        print("Model:", GEMINI_MODEL)
        print("=============================================\n")

        raise RuntimeError(
            get_error_message(error)
        ) from error
