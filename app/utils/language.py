from langdetect import detect, LangDetectException

def detect_language(text: str) -> str:
    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        return "unknown"

def needs_translation(lang: str) -> bool:
    return lang not in ("en", "unknown")