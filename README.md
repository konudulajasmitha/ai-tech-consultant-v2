# AI Tech Consultant Toolkit

Three-task reference workflow built around a FastAPI Knowledge Brain service (Task 1 on http://127.0.0.1:8001), an Inbox Triage Agent (Task 2), and a Meeting-to-Scope Agent (Task 3), plus an evaluation suite (evals/run_evals.py).

## Quick Start
1. Create and activate .venv, then install dependencies: pip install -r requirements.txt
2. Start Task 1: $env:PYTHONPATH = (Get-Location).Path; python -m uvicorn task1_knowledge_brain.app.main:app --host 127.0.0.1 --port 8001 --reload
3. In a second terminal with .venv active and $env:PYTHONPATH set, run python run_pipeline.py and python evals\run_evals.py.

## Repository Structure
- 	ask1_knowledge_brain/app/main.py: FastAPI service exposing /health, /query, and /human-tasks
- 	ask2_inbox_agent/agent.py: HTTP client for Task 1, high-risk human review guardrails, and draft-vs-sent streak tracking
- 	ask3_meeting_to_scope/scope_agent.py: Quote/timestamp extraction, ambiguity detection, feasibility checks via Task 1, and baseline diffing
- un_pipeline.py & evals/run_evals.py: End-to-end runner and 20+ test cases per task
