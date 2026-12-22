import json
import re
import os
from google import genai
from google.genai import types

# Approximate reference values per 100 g. These are generic estimates, not exact recipe data.
FOOD_CATALOG = {
    "Cooked white rice": {"calories":130,"protein_g":2.7,"carbs_g":28.2,"fat_g":0.3,"fiber_g":0.4},
    "Chapati / roti": {"calories":297,"protein_g":9.8,"carbs_g":46.1,"fat_g":7.5,"fiber_g":7.0},
    "Dal (cooked)": {"calories":116,"protein_g":9.0,"carbs_g":20.0,"fat_g":0.4,"fiber_g":7.9},
    "Paneer": {"calories":265,"protein_g":18.3,"carbs_g":1.2,"fat_g":20.8,"fiber_g":0},
    "Boiled egg": {"calories":155,"protein_g":12.6,"carbs_g":1.1,"fat_g":10.6,"fiber_g":0},
    "Banana": {"calories":89,"protein_g":1.1,"carbs_g":22.8,"fat_g":0.3,"fiber_g":2.6},
    "Apple": {"calories":52,"protein_g":0.3,"carbs_g":13.8,"fat_g":0.2,"fiber_g":2.4},
    "Idli": {"calories":58,"protein_g":2.0,"carbs_g":12.0,"fat_g":0.4,"fiber_g":0.8},
    "Dosa": {"calories":168,"protein_g":3.9,"carbs_g":28.0,"fat_g":4.0,"fiber_g":1.0},
    "Samosa": {"calories":262,"protein_g":5.0,"carbs_g":31.0,"fat_g":13.0,"fiber_g":2.5},
    "Poha": {"calories":130,"protein_g":2.6,"carbs_g":24.0,"fat_g":3.0,"fiber_g":1.5},
    "Chicken breast (cooked)": {"calories":165,"protein_g":31.0,"carbs_g":0,"fat_g":3.6,"fiber_g":0},
    "Mixed vegetable curry": {"calories":95,"protein_g":3.0,"carbs_g":12.0,"fat_g":4.0,"fiber_g":3.0},
    "Plain yogurt": {"calories":61,"protein_g":3.5,"carbs_g":4.7,"fat_g":3.3,"fiber_g":0},
    "Almonds": {"calories":579,"protein_g":21.2,"carbs_g":21.6,"fat_g":49.9,"fiber_g":12.5},
}

def estimate_from_catalog(food_name, grams):
    ref = FOOD_CATALOG[food_name]
    factor = float(grams) / 100.0
    return {
        "food": food_name, "portion_g": float(grams),
        **{k: round(v * factor, 1) for k, v in ref.items()}
    }


def analyze_with_gemini(image, api_key):
    """Analyze food images with retry and fallback support."""
    import time
    import random

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    prompt = """
Analyze this food photograph for a personal food diary.
Return ONLY valid JSON in this schema:
{
  "items": [
    {
      "food": "Food name",
      "portion_g": 100,
      "calories": 150,
      "protein_g": 5,
      "carbs_g": 20,
      "fat_g": 5,
      "fiber_g": 2
    }
  ]
}
Do not invent invisible ingredients.
If the image is unclear, use a cautious generic label.
Return an empty items list if no food is visible.
"""

    primary = os.getenv(
        "GEMINI_MODEL", "gemini-3.5-flash-lite"
    ).strip()

    fallback = os.getenv(
        "GEMINI_FALLBACK_MODEL", "gemini-3.8-flash"
    ).strip()

    client = genai.Client(api_key=api_key)

    models = [primary]
    if fallback and fallback != primary:
        models.append(fallback)

    last_error = None

    for model in models:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[prompt, image],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2
                    )
                )

                data = json.loads(response.text or "")
                items = data.get("items", [])
                clean = []

                for x in items:
                    if not isinstance(x, dict):
                        continue

                    item = {
                        "food": str(x.get("food", "Food item"))[:100],
                        "portion_g": max(
                            1, min(float(x.get("portion_g", 100)), 3000)
                        )
                    }

                    for key in [
                        "calories", "protein_g", "carbs_g",
                        "fat_g", "fiber_g"
                    ]:
                        item[key] = round(
                            max(0, min(float(x.get(key, 0)), 10000)), 1
                        )

                    clean.append(item)

                if not clean:
                    raise ValueError(
                        "No food detected. Try a clearer image."
                    )

                return clean

            except ValueError:
                raise

            except Exception as exc:
                last_error = exc
                message = str(exc).lower()

                transient = any(code in message for code in [
                    "503", "unavailable", "429",
                    "resource_exhausted", "500",
                    "502", "504", "timeout",
                    "temporarily", "overloaded"
                ])

                if transient and attempt < 2:
                    time.sleep(
                        (2 ** attempt) + random.uniform(0, 0.5)
                    )
                    continue

                if transient:
                    break

                raise RuntimeError(
                    f"Gemini request failed: {exc}"
                ) from exc

    raise RuntimeError(
        "Gemini photo analysis is temporarily busy. "
        "Please try again later or use Manual Food Entry. "
        f"Details: {str(last_error)[:150]}"
    )



def _offline_meal_ideas(ingredients, preference="Balanced", allergies="", count=3, reason="AI service unavailable"):
    """Create practical rule-based meal ideas when Gemini cannot be reached."""
    raw_items = [x.strip() for x in re.split(r"[,;\n]+", str(ingredients)) if x.strip()]
    blocked = {x.strip().lower() for x in re.split(r"[,;\n]+", str(allergies or "")) if x.strip()}
    available = [x for x in raw_items if not any(b in x.lower() for b in blocked)]
    if not available:
        available = ["available vegetables"]
    lower = " ".join(available).lower()
    has_paneer = "paneer" in lower
    has_rice = "rice" in lower
    has_egg = "egg" in lower
    has_oats = "oat" in lower
    has_dal = "dal" in lower or "lentil" in lower
    base = ", ".join(available)

    ideas = []
    if has_paneer and has_rice:
        ideas.extend([
            {"name": "Paneer Rice Bowl", "ingredients": ["Cooked rice", "Paneer", "Onion and tomato if available", "Basic spices", "A little oil"], "steps": ["Cube the paneer and lightly sauté it with a little oil and spices.", "Add chopped onion and tomato if available; cook until softened.", "Serve the paneer mixture over cooked rice."], "estimated_calories": None, "note": "A simple meal using your paneer and rice. Portion sizes and added oil change the nutrition."},
            {"name": "Homestyle Paneer Fried Rice", "ingredients": ["Cooked rice", "Paneer", "Any available vegetables", "Pepper and basic spices", "A little oil"], "steps": ["Crumble or cube the paneer.", "Sauté available vegetables and paneer with pepper and spices.", "Add cooked rice and stir-fry until hot."], "estimated_calories": None, "note": "Use leftover rice that has been cooled and stored safely."},
            {"name": "Paneer Masala with Rice", "ingredients": ["Paneer", "Rice", "Tomato or yogurt if available", "Basic spices"], "steps": ["Cook rice separately.", "Simmer tomato or yogurt with spices to make a simple masala base.", "Add paneer and heat gently; serve with rice."], "estimated_calories": None, "note": "Adjust spices and serving size to your preference."},
            {"name": "Paneer Rice Patties", "ingredients": ["Cooked rice", "Crumbled paneer", "Spices", "A little oil"], "steps": ["Mix cooked rice and crumbled paneer with spices.", "Shape into small patties; add a little binding ingredient if available.", "Pan-cook until lightly golden on both sides."], "estimated_calories": None, "note": "Patties may need a binder such as flour; this is optional and depends on what you have."},
            {"name": "Quick Paneer Rice Salad Bowl", "ingredients": ["Cooked and cooled rice", "Paneer", "Cucumber or tomato if available", "Lemon and herbs if available"], "steps": ["Cook or lightly sauté the paneer.", "Combine with cooled rice and available chopped vegetables.", "Season with lemon, herbs and spices."], "estimated_calories": None, "note": "Keep cooked rice refrigerated promptly and avoid leaving it at room temperature."},
        ])
    elif has_paneer:
        ideas.extend([
            {"name": "Quick Paneer Bhurji", "ingredients": ["Paneer", "Onion or tomato if available", "Basic spices"], "steps": ["Crumble paneer.", "Sauté available vegetables with spices.", "Add paneer and cook for a few minutes."], "note": "Serve with any available grain or flatbread."},
            {"name": "Spiced Paneer Skillet", "ingredients": ["Paneer", "Available vegetables", "Basic spices"], "steps": ["Cube paneer.", "Sauté vegetables and spices.", "Add paneer and cook until heated through."], "note": "Use a modest amount of oil."},
        ])
    elif has_rice:
        ideas.extend([
            {"name": "Vegetable Rice Bowl", "ingredients": ["Rice", "Available vegetables", "Basic spices"], "steps": ["Cook rice.", "Sauté vegetables with spices.", "Serve the vegetables over rice."], "note": "Add a protein source if available for a more balanced meal."},
            {"name": "Simple Spiced Rice", "ingredients": ["Rice", "Available vegetables or herbs", "Basic spices"], "steps": ["Cook rice.", "Lightly sauté available vegetables or herbs.", "Mix with rice and season to taste."], "note": "This is a simple suggestion; nutrition depends on the ingredients and portions."},
        ])
    else:
        ideas.extend([
            {"name": "Quick Ingredient Bowl", "ingredients": available, "steps": [f"Prepare the ingredients safely: {base}.", "Combine and season using spices or herbs you have.", "Serve in a portion that suits your appetite."], "note": "Add a protein, vegetable and grain where available for variety."},
            {"name": "Simple Pan Meal", "ingredients": available, "steps": ["Chop ingredients into even pieces.", "Cook thoroughly in a pan with a little oil and seasoning.", "Serve warm."], "note": "Cooking time depends on the ingredients used."},
        ])

    # Avoid suggesting a blocked ingredient in recipe ingredients or steps.
    safe = []
    for idea in ideas:
        text_blob = " ".join([idea.get("name", ""), *idea.get("ingredients", []), *idea.get("steps", [])]).lower()
        if any(term in text_blob for term in blocked):
            continue
        idea["estimated_calories"] = None
        idea["generation_source"] = "offline"
        idea["fallback_reason"] = reason
        safe.append(idea)
    if not safe:
        safe = [{"name": "Simple meal with available ingredients", "ingredients": available,
                 "steps": ["Prepare the listed ingredients safely.", "Cook them thoroughly using your preferred method.", "Season to taste and serve."],
                 "note": "Check labels and avoid cross-contact with allergens.", "estimated_calories": None,
                 "generation_source": "offline", "fallback_reason": reason}]
    return (safe * ((int(count) + len(safe) - 1) // len(safe)))[:int(count)]


def generate_meal_ideas(api_key, ingredients, preference="Balanced", allergies="", count=3):
    """Generate meal ideas with transient-error retries and a local offline fallback."""
    count = max(1, min(int(count), 5))
    if not str(ingredients).strip():
        raise ValueError("Please enter at least one ingredient.")
    if not api_key:
        return _offline_meal_ideas(ingredients, preference, allergies, count, "Gemini API key is not configured")

    prompt = f"""Create {count} practical meal ideas using these available ingredients: {ingredients}.
Preference: {preference}. Avoid these ingredients: {allergies or 'none specified'}.
Return JSON only: {{\"ideas\":[{{\"name\":\"Meal\",\"ingredients\":[\"item\"],\"steps\":[\"step\"],\"estimated_calories\":350,\"note\":\"brief caveat\"}}]}}.
Return no more than {count} ideas. Do not include ingredients listed under Avoid. Do not claim medical suitability or guarantee nutrition values. Mention cross-contamination if allergies are specified."""

    import time
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    last_error = None
    for attempt in range(3):
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json", temperature=0.4
                ),
            )
            data = json.loads(response.text or "{}")
            ideas = data.get("ideas", [])
            if not isinstance(ideas, list) or not ideas:
                raise ValueError("The AI returned no meal ideas.")
            cleaned = []
            blocked = [x.strip().lower() for x in re.split(r"[,;\n]+", str(allergies or "")) if x.strip()]
            for idea in ideas[:count]:
                if not isinstance(idea, dict):
                    continue
                item = {
                    "name": str(idea.get("name", "Meal idea"))[:120],
                    "ingredients": [str(x)[:100] for x in idea.get("ingredients", []) if isinstance(x, (str, int, float))],
                    "steps": [str(x)[:500] for x in idea.get("steps", []) if isinstance(x, (str, int, float))],
                    "note": str(idea.get("note", "Nutrition values are estimates only."))[:500],
                    "generation_source": "gemini",
                }
                if idea.get("estimated_calories") is not None:
                    try:
                        item["estimated_calories"] = max(0, min(float(idea["estimated_calories"]), 5000))
                    except (TypeError, ValueError):
                        pass
                blob = " ".join([item["name"], *item["ingredients"], *item["steps"]]).lower()
                if not any(term in blob for term in blocked):
                    cleaned.append(item)
            if cleaned:
                return cleaned
            raise ValueError("The AI response did not contain usable meal ideas.")
        except Exception as exc:
            last_error = exc
            message = str(exc).lower()
            transient = any(code in message for code in ("503", "unavailable", "429", "resource_exhausted", "500", "502", "504", "deadline", "timeout", "temporarily"))
            if transient and attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            break

    return _offline_meal_ideas(ingredients, preference, allergies, count,
                               f"Gemini could not respond after retrying: {str(last_error)[:180]}")

def ask_nutrition_assistant(api_key, question):
    client = genai.Client(api_key=api_key)
    prompt = f"""You are a cautious general food and nutrition information assistant. Answer clearly and concisely.
Do not diagnose, prescribe diets, recommend supplements or claim a food is safe for a specific allergy.
For medical conditions, pregnancy, eating disorders or disease-specific diets, advise consulting a qualified clinician/dietitian.
Question: {question}"""
    response = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"), contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3))
    return response.text or "I couldn't create an answer. Please try again."
