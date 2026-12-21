"""Safety validation, disclaimers, and emergency guidance for RADHA AI."""

import re

EMERGENCY_KEYWORDS = [
    "chest pain",
    "heart attack",
    "can't breathe",
    "cannot breathe",
    "shortness of breath",
    "severe bleeding",
    "unconscious",
    "fainting",
    "stroke",
    "seizure",
    "suicidal",
    "overdose",
    "anaphylaxis",
    "سینے میں درد",
    "سانس لینے میں تکلیف",
    "شدید خون",
    "بے ہوش",
    "خودکشی",
]

PRESCRIPTION_PATTERNS = [
    r"\b(prescribe|prescribing|you should take|take \d+\s*(mg|ml|tablets?|pills?))\b",
    r"\b(your diagnosis is|you definitely have|confirmed diagnosis)\b",
]

DISCLAIMER_EN = (
    "\n\nDisclaimer: RADHA provides educational information only—not a medical diagnosis, "
    "prescription, or replacement for a qualified doctor."
)

DISCLAIMER_UR = (
    "\n\nانتباہ: رادھا صرف تعلیمی معلومات فراہم کرتا ہے؛ یہ طبی تشخیص، نسخہ، "
    "یا ڈاکٹر کے مشورے کا متبادل نہیں ہے۔"
)

EMERGENCY_NOTICE_EN = (
    "URGENT: Your message may describe a medical emergency. "
    "Please seek immediate emergency medical care or contact your local emergency services right away."
)

EMERGENCY_NOTICE_UR = (
    "فوری انتباہ: آپ کا پیغام کسی ہنگامی طبی صورتحال کی نشاندہی کر سکتا ہے۔ "
    "براہِ کرم فوراً ایمرجنسی طبی امداد حاصل کریں یا مقامی ایمرجنسی سروسز سے رابطہ کریں۔"
)


def is_emergency(text: str) -> bool:
    """Return True if the query contains emergency keywords."""
    if not text:
        return False
    lowered = text.lower()
    return any(keyword in lowered for keyword in EMERGENCY_KEYWORDS)


def get_disclaimer(language: str = "en") -> str:
    """Return the standard medical disclaimer in English or Urdu."""
    return DISCLAIMER_UR if (language or "en").lower().startswith("ur") else DISCLAIMER_EN


def get_emergency_notice(language: str = "en") -> str:
    """Return the emergency guidance notice in English or Urdu."""
    return EMERGENCY_NOTICE_UR if (language or "en").lower().startswith("ur") else EMERGENCY_NOTICE_EN


def check_prescription_risk(response_text: str) -> bool:
    """Detect if a generated response accidentally sounds like a diagnosis or prescription."""
    if not response_text:
        return False
    return any(re.search(pattern, response_text, flags=re.IGNORECASE) for pattern in PRESCRIPTION_PATTERNS)


def apply_safety_filters(response_text: str, query: str, language: str = "en") -> dict:
    """Apply emergency checks, prescription/diagnosis checks, and disclaimers."""
    flags = []
    emergency = is_emergency(query)
    final_text = (response_text or "").strip()

    if emergency:
        flags.append("emergency_detected")
        notice = get_emergency_notice(language)
        final_text = f"{notice}\n\n{final_text}" if final_text else notice

    if check_prescription_risk(final_text):
        flags.append("prescription_or_diagnosis_warning")
        if (language or "en").lower().startswith("ur"):
            final_text += "\n\n(نوٹ: دوا کی تجویز یا تشخیص کے لیے مستند ڈاکٹر سے رجوع کریں۔)"
        else:
            final_text += "\n\n(Note: Please consult a licensed doctor for any diagnosis or medication decisions.)"

    disclaimer = get_disclaimer(language)
    if disclaimer.strip() not in final_text:
        final_text += disclaimer

    return {
        "answer": final_text,
        "emergency": emergency,
        "flags": flags,
    }
