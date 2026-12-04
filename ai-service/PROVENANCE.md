# Original AI service — sanitized source edition

This directory restores the source-derived Python AI service as a separate runnable component. The existing root portfolio package remains unchanged.

- Original architecture: specialized LLM agents, document extraction, chunking, Ollama embeddings, PostgreSQL/pgvector, BM25 candidate retrieval, CrossEncoder reranking, structured schemas, scoring, ROI and report generation.
- Sanitization: original credentials, private tender records, company data, branding, actual commercial policy values and unused hardcoded resource-rate table are excluded. Commercial thresholds and resource effort increments are configurable public demonstration values; configure your own rules. Generic prompts retain their output contracts with fictional financial examples.
- Local sandbox only: no production authorization layer is shipped. Never expose this service publicly; use fictional or authorized inputs. Estimates and GO/NO_GO outputs require human review.
- The original BM25 branch uses up to 50 vector-retrieved candidates, not an independent exhaustive lexical corpus.
- Start in this directory with Python 3.12, install requirements, configure DATABASE_URL and OLLAMA_BASE_URL, prepare a disposable pgvector database, and run `uvicorn app.main:app --host 127.0.0.1 --port 8001`. For Docker set POSTGRES_USER, POSTGRES_PASSWORD and DATABASE_URL to locally chosen credentials; the database hostname inside Compose is postgres. Install/pull the configured Ollama models separately. Do not commit local .env, data or results.
- Full live integration with the PostgreSQL and Ollama services is not claimed as validated.
