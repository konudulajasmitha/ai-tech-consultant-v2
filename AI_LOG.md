# AI Development Log

1. Prompt: Set up a clean i-tech-consultant-v2 folder and .venv on Windows PowerShell -> Used PowerShell commands to isolate the new build and .gitignore .venv and .env.
2. Prompt: Build FastAPI Knowledge Brain on 127.0.0.1:8001 -> Created 	ask1_knowledge_brain/app/main.py with /health, /query, and explicit 
eeds_human escalation.
3. Prompt: Build Task 2 Inbox Agent over HTTP with approval guardrails -> Implemented 	ask2_inbox_agent/agent.py with timeout handling, high-risk review flags, and draft-vs-sent streak logic.
4. Prompt: Build Task 3 Meeting-to-Scope with quotes, feasibility, and baseline diff -> Implemented 	ask3_meeting_to_scope/scope_agent.py with speaker/timestamp quotes, ambiguity flags, and approved-baseline diffing.
5. Prompt: Create un_pipeline.py and 20+ eval cases per task -> Added end-to-end runner and evals/run_evals.py covering normal, edge, and escalation cases.

Rejected AI Suggestion: Skipping separate human review on high-risk categories when an approval streak is high—rejected so refunds, legal, security, and serious complaints always require human review.
