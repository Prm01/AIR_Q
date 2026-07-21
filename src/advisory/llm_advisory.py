import os
import logging
import re
from src.advisory.health_advisory import get_health_advisory as template_advisory
from src.advisory.health_advisory import AQI_BREAKPOINTS

logger = logging.getLogger(__name__)

LANG_MAP = {
    "en": "English", "hi": "Hindi", "bn": "Bengali", "ta": "Tamil",
    "te": "Telugu", "kn": "Kannada", "mr": "Marathi", "gu": "Gujarati",
    "pa": "Punjabi", "ur": "Urdu", "ml": "Malayalam", "or": "Odia",
    "as": "Assamese",
}


def _generate_with_transformers(aqi, city, dominant_pollutant, language="en", category="Moderate"):
    try:
        from transformers import pipeline

        lang_name = LANG_MAP.get(language, language)
        prompt = (
            f"Generate a short health advisory for {city}, India. "
            f"Current AQI is {aqi} ({category}). Dominant pollutant: {dominant_pollutant}. "
            f"Write in {lang_name}. Include: 1) current risk level, "
            f"2) who is most vulnerable, 3) specific actions to take. "
            f"Keep it brief, actionable, and local."
        )

        gen = pipeline("text2text-generation", model="google/flan-t5-small", max_new_tokens=100)
        result = gen(prompt)
        if result and len(result) > 0:
            return result[0]["generated_text"]
    except Exception as e:
        logger.warning(f"Transformers LLM failed: {e}")
    return None


def _generate_with_gemini(aqi, city, dominant_pollutant, language="en", category="Moderate"):
    try:
        import google.generativeai as genai

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return None

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        lang_name = LANG_MAP.get(language, language)
        prompt = (
            f"You are a public health advisor for {city}, India. "
            f"Current AQI is {aqi} ({category}). Dominant pollutant: {dominant_pollutant}. "
            f"Write a health advisory in {lang_name} covering: "
            f"risk level, who is vulnerable, specific actions. Be brief and actionable."
        )
        response = model.generate_content(prompt)
        if response and response.text:
            return response.text
    except Exception as e:
        logger.warning(f"Gemini LLM failed: {e}")
    return None


def get_llm_advisory(aqi, city, dominant_pollutant="PM2.5", language="en", category="Moderate"):
    text = _generate_with_transformers(aqi, city, dominant_pollutant, language, category)
    if text:
        return {"source": "HuggingFace (flan-t5)", "text": text}

    text = _generate_with_gemini(aqi, city, dominant_pollutant, language, category)
    if text:
        return {"source": "Gemini 1.5 Flash", "text": text}

    fallback = template_advisory(aqi, city, language=language)
    return {"source": "Template", "text": fallback["advisory_preferred"]}
