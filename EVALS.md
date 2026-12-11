# Evaluation Report

## 1. Suite Structure
evals/run_evals.py runs 20+ test cases across each task (T1-01..T1-21, T2-01..T2-20, T3-01..T3-21), measuring pass/fail outcomes and per-call latency in milliseconds against http://127.0.0.1:8001.

## 2. Recorded Results
Run python evals\run_evals.py with Uvicorn active on port 8001 and record the exact output counts and average latency (vg_latency_ms) from your terminal run here before final submission.

## 3. Failure Modes & Fixes
- Missing pp attribute in 	ask1_knowledge_brain/app/main.py: Fixed by defining pp = FastAPI(...) and /health, /query, and /human-tasks routes.
- PowerShell SyntaxError during inline import check: Fixed by importing diff_against_approved_baseline directly without a conditional expression inside the import list.
- Unreachable port 8001 when testing from a fresh shell: Fixed by keeping Uvicorn running in Terminal 1 and running client commands from a second terminal with .venv and PYTHONPATH set.
