# RADHA Integration Validation Report

**Validation date:** 2026-12-21  
**Status:** Static validation passed; full runtime test suite BLOCKED in the provided execution environment. This project must not be represented as fully tested or production-ready yet.

## Checks completed

| Check | Result | Notes |
|---|---|---|
| Python AST parsing | PASS | All 65 Python source files parsed successfully. |
| `python -m compileall -q .` | PASS | Bytecode compilation completed without syntax errors. |
| Mandatory model policy | PASS (static) | Canonical AI module and Flask config specify `openai/gpt-oss-120b`; legacy root import delegates to canonical module. |
| WHO chunk/source registry consistency | PASS (metadata) | All 10 chunk source IDs map to the verified source ID in the registry. |
| WHO source preservation | PASS | WHO diabetes source file matches the uploaded archive byte-for-byte. |
| FAISS index preservation | PASS | `healthcare.index` matches the uploaded archive byte-for-byte. |
| Credential-pattern scan | PASS (working tree) | No common Groq/OpenAI/GitHub/AWS token patterns found in deployable source files. `.env` was excluded from delivery. |
| PowerPoint artifact | PASS | 13-slide deck saved and reopened with python-pptx. |
| Flask pytest suite | BLOCKED | `pytest -q` cannot import the application because Flask is not installed in the execution environment. |
| Streamlit runtime | BLOCKED | Streamlit, Groq, FAISS and Sentence Transformers are not installed in the execution environment. |
| Live Groq call | NOT RUN | Requires the project owner's real Groq API key and network access. |
| Live FAISS retrieval | NOT RUN | Requires FAISS and the Sentence Transformers model runtime. |

## Required before calling this complete

1. Install `requirements.txt` in Python 3.11 in a clean virtual environment.
2. Run `pytest -q` and resolve every failure.
3. Run Flask login, registration, clinic, appointment and admin smoke tests.
4. Run Streamlit with real deployment secrets and verify shared database behavior.
5. Run a real Groq request using `openai/gpt-oss-120b` and verify the configured account has access.
6. Run a WHO-supported retrieval query and inspect the returned citation against the registry.
7. Verify the no-evidence and emergency fallbacks.
8. Test the deployment on Streamlit Community Cloud with a managed database before accepting real user data.

No API key or deployment URL has been invented. The local `.env` supplied in the archive contained a placeholder value, not a usable Groq credential; it has been excluded from the output.

## Credential-history finding

A scan of the uploaded archive's 39 Git commits found Groq-key-pattern strings in historical commit objects. The `.git` directory has been removed from the delivery so the new GitHub repository starts with clean history. Treat any Groq key ever used in the old repository as exposed and revoke/rotate it before deployment. The current uploaded `.env` contained only a placeholder and is not included in the delivery.
