# Security Notes

This repository is a local modeling prototype and does not require production credentials.

## Policy
- Do not commit API keys, tokens, or private credentials.
- Do not commit customer data or proprietary documents.
- Keep `.env` files local; `.gitignore` blocks common secret file patterns.

## Scope
Current pipeline operates on user-provided local text files and emits local JSON artifacts.
Optional adapters can ingest local PDFs and public YouTube transcripts without storing credentials in this repo.
