# RADHA Demo Script (3–5 minutes)

**Target duration:** approximately 4 minutes  
**Demo data:** synthetic accounts and fictional clinic entries only. Never use real patient records.

## 0:00–0:30 — Introduction

“Hello, today I’m presenting RADHA, a healthcare navigation platform. RADHA brings together verified clinic discovery, appointment requests, role-based administration and an AI assistant designed to provide general health information grounded in registered sources. It is not a diagnostic or prescribing system.”

## 0:30–1:10 — Clinic discovery

“Here is the clinic directory. Public users can search verified clinics by name, district, address or service. Only clinics that have passed the platform’s verification workflow appear in the public directory. This helps separate submitted clinic information from information approved for public discovery.”

Demonstrate the search field and open one synthetic verified clinic.

## 1:10–1:55 — Account and appointment workflow

“I’ll sign in with a demo patient account. A patient can request an appointment at a verified clinic, choose a future date and preferred time slot, and add a short reason. The request is not automatically confirmed; it remains Pending until an authorized provider or administrator makes a decision.”

Submit one synthetic appointment request and show its Pending status in the patient view.

## 1:55–2:55 — AI and evidence retrieval

“RADHA’s AI uses Groq with the required `openai/gpt-oss-120b` model. Before generating a health-education response, RADHA retrieves relevant chunks from the existing FAISS index and checks their source IDs against the verified source registry. The current supplied knowledge base includes a WHO diabetes fact sheet, so the demo will ask a question within that subject area.”

Ask a general diabetes education question. Point out the displayed source citation and disclaimer. Explain that if relevant verified evidence is unavailable, RADHA returns a limitation message rather than inventing an answer or citation.

## 2:55–3:35 — Admin workflow and safety

“Administrators can review platform activity and make authorized appointment decisions. RADHA also checks for emergency language before calling the AI model. In a possible emergency, the system displays urgent-care guidance instead of treating the chatbot as an emergency service.”

Show the synthetic appointment in the admin view. Do not trigger a distressing or graphic example.

## 3:35–4:05 — Architecture and deployment

“The original Flask application, database models, frontend and WHO/FAISS assets have been retained. A Streamlit interface reuses the same Flask application factory and data models. Deployment credentials are configured through Streamlit Secrets and are not stored in the repository. For durable hosted records, a managed PostgreSQL database is required.”

## 4:05–4:20 — Closing

“RADHA is designed to make healthcare services easier to discover and general health information more traceable. Before production use, the platform still requires full environment-based testing, clinical review, privacy review and operational monitoring. Thank you.”

## Demo checklist

- [ ] Configure a real Groq key in local environment or Streamlit Secrets.
- [ ] Confirm `openai/gpt-oss-120b` is accessible for the account.
- [ ] Use synthetic patient/provider/admin accounts.
- [ ] Confirm WHO retrieval and citations before recording.
- [ ] Confirm the missing-evidence fallback.
- [ ] Confirm emergency flow without recording sensitive user information.
- [ ] Hide secrets, database credentials and personal information from the recording.
