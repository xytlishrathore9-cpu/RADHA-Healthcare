# RADHA Product Requirements Document (PRD)

**Version:** 1.0  
**Product:** RADHA — Healthcare Navigation & Evidence-Based AI  
**Status:** Integration handoff draft  
**Primary interfaces:** Flask web application and Streamlit Community Cloud

## 1. Product overview

RADHA is a healthcare navigation platform that helps users discover verified clinics, request appointments, and access general health education grounded in registered healthcare sources. It builds on the supplied Flask application, HTML/JavaScript portal, database models, WHO diabetes knowledge base and FAISS retrieval assets.

## 2. Problem statement

People need a simple way to find healthcare services and understand general health information. Clinic data and appointment workflows can be fragmented, while generic AI answers may be inaccurate or lack traceable sources. RADHA combines a verified-clinic directory, appointment request workflow and evidence-constrained AI assistant.

## 3. Goals

- Preserve the existing Flask workflows and source data.
- Provide patient, provider and administrator roles.
- Show only verified clinics in public discovery and booking.
- Keep appointment requests pending until an authorized party decides them.
- Use Groq with the single mandatory model `openai/gpt-oss-120b` for all generative AI calls.
- Retrieve healthcare evidence from the existing FAISS index and validate source IDs against the verified source registry.
- Return source citations only when matching verified evidence is available.
- Provide a Streamlit interface that reuses existing Flask models and services.
- Keep secrets out of source control and deployment files.

## 4. Non-goals

- Diagnosis, triage, prescribing or treatment decisions.
- Replacing a clinician or emergency service.
- Claiming the WHO diabetes source covers all health topics.
- Automatically approving appointments.
- Replacing the existing FAISS/WHO corpus with a newly generated knowledge base.
- Treating Streamlit's ephemeral local disk as durable production storage.

## 5. User roles and capabilities

| Role | Capabilities |
|---|---|
| Patient | Register, sign in, view verified clinics, request appointments, view own requests, ask general evidence-grounded health questions. |
| Provider | Manage owned clinic records and provider-side appointment workflows through the Flask application, subject to existing authorization and verification rules. |
| Administrator | Review platform records, verify clinics/providers, manage content/users and make appointment decisions through protected admin workflows. |
| Public visitor | Browse public pages and verified clinic information; account required for protected actions. |

## 6. Functional requirements

### Authentication
- Registration creates patient accounts only; admin privileges cannot be selected publicly.
- Passwords are stored as Werkzeug password hashes.
- Login rejects invalid and deactivated accounts.
- Logout is a protected POST action in Flask and a protected JSON API action.

### Clinic directory
- Public lists and details expose verified clinics only.
- Search supports clinic name, district, address and service terms.
- Unverified clinic records remain unavailable to public discovery and appointment booking.

### Appointments
- Only patient accounts may submit requests.
- A request requires a verified clinic, valid future date within six months, supported time slot and short reason.
- Duplicate pending requests for the same patient, clinic and date are rejected.
- New requests remain Pending until authorized clinic staff or an administrator decides them.
- Patients can view their own appointment records; providers/admins receive only records permitted by role.

### AI assistant and RAG
- All model calls use Groq API and `openai/gpt-oss-120b`.
- Emergency phrase detection runs before model calls.
- Health education requires retrieved evidence with a source ID in the verified registry and a score at or above the configured similarity threshold.
- Citations must come from the registry entry associated with retrieved chunks; the model must not invent references.
- If evidence is missing or below threshold, RADHA returns a limitation message.
- Responses include a non-diagnostic healthcare disclaimer and must not prescribe medication.

### Streamlit integration
- Reuse the existing Flask application factory, SQLAlchemy models, password hashes, assistant and RAG pipeline.
- Provide account sign-in/registration, verified clinic discovery, patient appointment requests, AI Q&A and a basic admin appointment overview.
- Use Streamlit Secrets for deployment credentials.

## 7. Non-functional requirements

- Security: password hashing, role authorization, CSRF protection for Flask forms/API mutations, secure cookies in production, secrets excluded from Git.
- Privacy: collect minimal appointment information; discourage entry of identifying or extensive medical details into AI chat.
- Reliability: return safe fallback messages when Groq, embeddings, FAISS or the source registry is unavailable.
- Traceability: preserve source IDs and citations through retrieval and response assembly.
- Maintainability: keep Flask, AI, RAG, Streamlit and documentation concerns separated.
- Accessibility: readable layouts, semantic forms and responsive frontend behavior.

## 8. Data and integrations

- Database: SQLAlchemy models with SQLite for local development; managed PostgreSQL recommended for hosted production.
- LLM: Groq API using `openai/gpt-oss-120b`.
- Retrieval: FAISS similarity search over existing normalized embeddings; Sentence Transformers multilingual embedding model.
- Knowledge source: current registry entry identifies the WHO diabetes fact sheet. The checked-in source text, FAISS index and chunk metadata are retained.

## 9. Acceptance criteria

1. Flask application factory initializes without import errors when dependencies and configuration are installed.
2. Patient registration/login/logout and role restrictions pass automated tests.
3. Public clinic listing excludes unverified clinics.
4. Appointment creation rejects invalid dates, unverified clinics, duplicates and non-patient roles.
5. AI requests use only the required Groq model.
6. Emergency queries are handled without calling Groq.
7. RAG citations are emitted only for verified source-registry matches.
8. Missing evidence produces a limitation response.
9. Streamlit can reuse the existing database and services with secrets configured.
10. No `.env`, API key or local database is included in the deployment repository.

## 10. Risks and launch gates

- **Clinical safety:** qualified clinical review of prompts, source currency, thresholds and safety behavior is required before public healthcare use.
- **Coverage:** the current WHO diabetes corpus is narrow; unsupported topics must receive a limitation response.
- **Embedding dependency:** initial model download may require network access and can affect cold-start time.
- **Persistence:** Streamlit local disk is ephemeral; managed PostgreSQL is a production prerequisite.
- **Privacy/compliance:** privacy notice, consent, retention policy, access logging, incident response and jurisdictional review are required before real patient data is processed.
- **Verification:** full test execution must be performed in an environment with project dependencies installed; live Groq calls require a valid user-provided key.

## 11. Future improvements

- Add clinician-reviewed, versioned sources with scheduled revalidation.
- Expand the knowledge base only through a documented source approval and index-build process.
- Add automated evaluation sets for groundedness, citation precision, emergency detection and Urdu quality.
- Add database migrations, managed backups, rate limiting, audit trails and monitoring.
- Complete provider-side appointment controls and full admin analytics in the Streamlit interface if parity is required.
