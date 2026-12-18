"""
Standalone RAG evaluation framework for the SOP Assistant PoC.

Completely separate from the production app: everything here only ever
*imports* from `app` (read-only reuse of its retrieval/generation/db code),
never edits it. Safe to delete this whole folder without touching the app.

See evaluation/README.md for how to run it.
"""
