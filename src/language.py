import re
import unicodedata

DEVANAGARI_RANGE = (0x0900, 0x097F)

HINGLISH_WORDS = {
    "mera", "meri", "mere", "tera", "teri", "tum",
    "tumhara", "aap", "hum", "main", "mein",
    "kya", "kaise", "kyun", "kahan", "kab", "kaun",
    "hai", "hain", "ho", "tha", "thi", "the",
    "nahi", "nahin", "haan", "aur", "lekin",
    "bahut", "bohot", "accha", "achha", "acha",
    "mujhe", "tujhe", "hume", "humein",
    "yeh", "ye", "woh", "wo", "iska", "uska",
    "kuch", "sab", "abhi", "aaj", "kal",
    "yaar", "bhai", "dost", "log", "ladka", "ladki",
    "kar", "karo", "karna", "karta", "karte",
    "kiya", "gaya", "gayi", "gaye",
    "ja", "jana", "jaana", "jao", "aaya", "aayi",
    "raha", "rahi", "rahe", "hoga", "hogi",
    "chahiye", "sakta", "sakti", "sakte",
    "bol", "bolo", "bola", "samajh", "pata",
    "mil", "mila", "mujh", "tere",
    "ka", "ki", "ke", "ko", "se", "par",
    "pe", "toh", "bhi", "liye", "wala", "wali", "wale",
    "kyunki", "isliye", "agar", "jab", "jabki",
    "hamara", "hamare", "hamari", "thoda", "thodi",
    "dekho", "dekh", "samjha", "samjhe",
}

# Words that are stronger evidence of Hindi than short,
# ambiguous words such as "me", "to", "ka", or "is".
STRONG_HINDI_WORDS = {
    "mera", "meri", "mere", "tera", "teri", "tumhara",
    "mujhe", "tujhe", "hume", "humein", "kya", "kaise",
    "kyun", "kahan", "kab", "kaun", "nahi", "nahin",
    "haan", "bahut", "bohot", "bhai", "yaar", "ladka",
    "ladki", "kuch", "abhi", "aaj", "gaya", "gayi",
    "gaye", "raha", "rahi", "chahiye", "kyunki",
    "isliye", "hamara", "hamare", "hamari", "dekho",
    "samajh", "pata", "kaisa", "kaisi", "kaise",
    "aap", "hum", "woh", "yeh", "tera", "tere",
    "jyada", "zyada", "nuksaan", "hua", "hui", "hue",
    "sahi", "batao", "lagta", "kaash", "pahuchaya",
}

def detect_language(text, devanagari_threshold=0.5, latin_threshold=0.5):
    """Classify text as hi, hi-Latn, en, or other."""

    if not isinstance(text, str) or not text.strip():
        return "other"

    devanagari_count = sum(
        1 for char in text
        if DEVANAGARI_RANGE[0] <= ord(char) <= DEVANAGARI_RANGE[1]
    )
    latin_count = sum(
        1 for char in text
        if "LATIN" in unicodedata.name(char, "")
    )
    letters = sum(1 for char in text if char.isalpha())

    if letters == 0:
        return "other"

    devanagari_ratio = devanagari_count / letters
    latin_ratio = latin_count / letters

    if devanagari_ratio >= devanagari_threshold:
        marathi_words = {"आहे", "माझा", "माझी", "माझे", "आणि"}
        words = set(text.split())

        if words & marathi_words:
            return "other"
        return "hi"

    if latin_ratio >= latin_threshold:
        words = re.findall(r"[a-zA-Z]+", text.lower())
        matches = set(words) & HINGLISH_WORDS
        strong_matches = set(words) & STRONG_HINDI_WORDS

        if len(words) <= 5:
            if strong_matches or len(matches) >= 2:
                return "hi-Latn"
        else:
            if len(strong_matches) >= 1 and len(matches) >= 2:
                return "hi-Latn"

        return "en"

    return "other"
