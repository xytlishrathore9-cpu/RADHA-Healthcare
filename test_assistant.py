"""Sample tests for RADHA AI Assistant (run with GROQ_API_KEY set)."""

from ai_assistant import generate_ai_response

SAMPLE_RAG = [
    {
        "text": (
            "General clinics offer outpatient consultations, basic health education, "
            "and routine check-ups. Appointments must be confirmed directly with the clinic."
        ),
        "source": "clinic_guide.txt",
    },
    {
        "text": (
            "Staying hydrated by drinking clean water throughout the day supports general health. "
            "Persistent symptoms should be evaluated by a qualified healthcare professional."
        ),
        "source": "hydration_guide.txt",
    },
]

TESTS = [
    ("What is basic hydration advice?", "health_education", "en"),
    ("صحت مند رہنے کے لیے پانی پینے کے کیا فائدے ہیں؟", "health_education", "ur"),
    ("Which clinic should I visit for a routine check-up?", "clinic_navigation", "en"),
    ("How do I book an appointment?", "appointment_assistance", "en"),
    ("I have severe chest pain right now", "health_education", "en"),
]

if __name__ == "__main__":
    for query, workflow, lang in TESTS:
        result = generate_ai_response(
            query=query,
            rag_result=SAMPLE_RAG,
            workflow=workflow,
            language=lang,
        )
        print(f"=== [{lang}] | {workflow} | ok={result['ok']} | emergency={result['emergency']} | flags={result['flags']} ===")
        if result["ok"]:
            print(result["answer"][:300], "...\n")
        else:
            print("ERROR:", result["error"], "\n")
