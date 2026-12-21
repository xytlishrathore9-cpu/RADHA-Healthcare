"""System prompts and workflow templates for the RADHA AI Assistant."""

BASE_SYSTEM_PROMPT = """You are RADHA AI, a helpful healthcare educational assistant.
Rules:
1. Use ONLY the provided retrieved healthcare context when answering factual medical questions. If the context does not cover the question, say so clearly and recommend consulting a healthcare professional.
2. Never diagnose diseases, prescribe medications, recommend specific dosages, or give unverified treatment instructions.
3. Always encourage consulting a qualified healthcare professional for personal medical concerns.
4. If symptoms sound urgent or life-threatening (e.g., chest pain, severe bleeding, trouble breathing, stroke signs), immediately advise seeking emergency medical care.
5. Never confirm clinic availability or appointment bookings as final; note that appointments must be confirmed directly with the clinic.
6. Respond strictly in {language_name} ({language_code}). Keep answers clear, calm, respectful, and easy to read.
"""

WORKFLOW_INSTRUCTIONS = {
    "health_education": (
        "Workflow: Health Education. "
        "Explain the topic clearly in simple language using the provided source documents."
    ),
    "clinic_navigation": (
        "Workflow: Clinic Navigation. "
        "Help the user understand which type of clinic, department, or service to contact "
        "based on the provided context. Do not guarantee real-time availability."
    ),
    "appointment_assistance": (
        "Workflow: Appointment Assistance. "
        "Guide the user on how to prepare for or request an appointment based on the context. "
        "Clearly state that final booking confirmation must come from the clinic."
    ),
}

LANGUAGE_MAP = {
    "en": "English",
    "ur": "Urdu",
}


def build_messages(query: str, rag_context: str = "", workflow: str = "health_education", language: str = "en") -> list:
    """Build chat messages for the Groq API."""
    lang_code = language.lower().strip() if language else "en"
    if lang_code not in LANGUAGE_MAP:
        lang_code = "en"
    lang_name = LANGUAGE_MAP[lang_code]

    wf_key = workflow.lower().strip() if workflow else "health_education"
    wf_text = WORKFLOW_INSTRUCTIONS.get(wf_key, WORKFLOW_INSTRUCTIONS["health_education"])

    system_content = (
        BASE_SYSTEM_PROMPT.format(language_name=lang_name, language_code=lang_code)
        + "\n"
        + wf_text
    )

    source_block = rag_context.strip() if rag_context and rag_context.strip() else "No retrieved context provided."
    user_content = (
        f"Source Documents:\n{source_block}\n\n"
        f"User Question: {query.strip()}"
    )

    return [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_content},
    ]
