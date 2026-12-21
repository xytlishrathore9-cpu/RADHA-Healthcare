# RADHA — Healthcare Navigation & Evidence-Based AI

RADHA is an existing Flask healthcare-navigation application with a bundled HTML/JavaScript portal, a Streamlit Community Cloud interface, role-based accounts, verified clinic listings, appointment requests, an administrator workflow, and a WHO-grounded retrieval-augmented AI assistant.

## Mandatory AI configuration

All RADHA AI entry points use **`openai/gpt-oss-120b` through the Groq API**. The model is fixed in the canonical AI module; a `GROQ_MODEL` environment override is intentionally ignored.

## Project structure

- `app.py`, `routes/`, `templates/`, `database/` — Flask application and original workflows.
- `frontend/` — existing standalone HTML/CSS/JavaScript portal, served same-origin at `/portal/`.
- `streamlit_app.py` — Streamlit interface reusing the Flask application factory and SQLAlchemy models.
- `ai/`, `agents/` — Groq adapter, safety pipeline and assistant service.
- `rag/` — FAISS retrieval, embeddings, source validation and citation assembly.
- `knowledge_base/` — existing WHO diabetes source, registry, FAISS index and chunk metadata. Do not delete or regenerate these files unless intentionally rebuilding the knowledge base.
- `docs/` — PRD and demo walkthrough.

## Local setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a real Groq API key plus a long random Flask secret:

```dotenv
GROQ_API_KEY=your_real_groq_api_key
SECRET_KEY=replace_with_a_long_random_secret
RADHA_ENV=development
```

Start Flask:

```powershell
python app.py
```

Open `http://127.0.0.1:5000/` for the original Flask site or `http://127.0.0.1:5000/portal/` for the bundled HTML/JS portal. Flask creates the local SQLite database in `instance/` when initialized. Use the existing registration flow to create an account. Do not make a normal user an administrator through public registration.

Start Streamlit in a second terminal:

```powershell
streamlit run streamlit_app.py
```

Streamlit requires the same `.env` configuration. The Streamlit and Flask interfaces use the same database models and existing healthcare knowledge base.

## RAG requirements and behavior

The checked-in FAISS index and chunk file are preserved. At runtime, RADHA loads the multilingual Sentence Transformers embedding model. The first run may need internet access to download that embedding model unless it is pre-cached. RADHA only presents generated health-education answers when the RAG engine returns sufficiently relevant chunks associated with a currently verified source-registry entry. When evidence is unavailable, the assistant returns a limitation message instead of inventing citations or medical facts.

The current registry includes a WHO diabetes fact sheet. Do not represent this as a comprehensive medical knowledge base. Source metadata and review dates should be reviewed by a qualified content owner before a production launch.

## Streamlit Community Cloud deployment

1. Create a new **private** GitHub repository initially if the project is not yet security-reviewed; switch to public only after confirming no sensitive data is present.
2. Upload the clean project files, excluding `.env`, `.git`, virtual environments, local databases, logs and credentials.
3. In Streamlit Community Cloud, create an app from the repository and select `streamlit_app.py` as the main file.
4. Add these values in **App → Settings → Secrets** (never commit them):

```toml
SECRET_KEY = "a-long-random-secret-value"
GROQ_API_KEY = "your-real-groq-api-key"
ADMIN_EMAIL = "your-admin-email@example.com"
ADMIN_PASSWORD = "a-unique-strong-admin-password"
# Strongly recommended: managed PostgreSQL for durable cloud data.
DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME"
```

5. RADHA creates the first administrator from `ADMIN_EMAIL` and `ADMIN_PASSWORD` if that email does not already exist. Keep these secrets private and rotate the admin password after initial setup. Verify database network access and backups.
6. Deploy, then test registration, login/logout, verified-clinic display, appointment creation, admin authorization, AI response, emergency handling and citations.

**Persistence warning:** Streamlit Community Cloud's local filesystem is not a durable production database. The default SQLite database is suitable for local development and short demos only. Configure managed PostgreSQL before accepting real user or appointment data. Also note that the current Streamlit admin UI supports basic appointment approval/rejection; provider-side workflows and the full moderation surface remain in the Flask application.

## Tests and checks

```powershell
python -m compileall -q .
pytest -q
```

Live Groq and RAG tests require a valid Groq key, network access, the embedding model, and installed FAISS/Sentence Transformers dependencies. Never place a live key in test fixtures or screenshots. Test against synthetic accounts and data, not real patient records.

## Security and healthcare limitations

- Keep `.env` and `.streamlit/secrets.toml` out of Git.
- Rotate any API key that has ever been committed or shared.
- Set a strong `SECRET_KEY`; production sessions require HTTPS.
- Use managed database storage, backups, least-privilege access and an appropriate privacy/security review before production.
- RADHA is not a diagnostic, prescribing or emergency-care service. Emergency messages should direct users to local emergency services or immediate in-person care.
- Do not enter patient-identifying or sensitive medical information into demos.

## Create and push a new GitHub repository

From the extracted project folder, after reviewing the files and confirming that `.env` is absent:

```powershell
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Prepare RADHA Flask and Streamlit integration"
git remote add origin https://github.com/YOUR-USERNAME/YOUR-NEW-REPOSITORY.git
git push -u origin main
```

Replace the repository URL with the real URL created in your GitHub account. Do not invent or reuse an old remote URL. Confirm that `.env`, `.streamlit/secrets.toml`, database files and API keys are not staged before committing.

## Important credential rotation notice

The uploaded archive's embedded Git history contains strings matching Groq API-key patterns, even though the current `.env` value is only a placeholder. The embedded `.git` history has been removed from this clean delivery, but removing history does not invalidate a credential that may already have been exposed. Revoke and replace any Groq API key that was ever used in this project before publishing or deploying it. Do not reuse a previously committed key.
