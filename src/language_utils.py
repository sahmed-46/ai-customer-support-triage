from langdetect import detect, LangDetectException


def detect_language(text: str) -> str:
    """
    Detect the language of a given text.
    Returns a language code like 'en', 'es', 'fr', etc.
    """
    if not text or not text.strip():
        return "unknown"

    try:
        return detect(text)
    except LangDetectException:
        return "unknown"


def is_english(text: str) -> bool:
    """
    Return True if the detected language is English.
    """
    return detect_language(text) == "en"