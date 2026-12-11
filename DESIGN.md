# System Design

## 1. Architecture Overview
The system separates knowledge retrieval and escalation (Task 1) from workflow agents (Task 2 and Task 3). Both 	ask2_inbox_agent/agent.py and 	ask3_meeting_to_scope/scope_agent.py communicate with http://127.0.0.1:8001/query over HTTP rather than duplicating retrieval logic locally.

## 2. Task 1: Knowledge Brain (127.0.0.1:8001)
Exposes /health, /query, and /human-tasks. When evidence is missing or unknown, it returns 
eeds_human: true with an explicit insufficient-evidence response instead of inventing an answer.

## 3. Task 2: Inbox Agent
Queries Task 1 over HTTP with a timeout and safely routes connection/HTTP errors or missing evidence to human review (equires_human_review: true). High-risk categories (efund, legal, security, serious_complaint) always require human review, and consecutive approval streaks reset if a draft is edited before sending or rejected.

## 4. Task 3: Meeting-to-Scope Agent
Preserves speaker and timestamp quotes, flags ambiguous phrasing or missing KB evidence, queries Task 1 before assigning feasibility and effort estimates, and diffs follow-up items against an approved baseline to flag net-new or changed scope.

## 5. Trade-Offs & Current Mode
This rebuild uses local rule/HTTP deterministic logic so it runs reliably offline on 127.0.0.1:8001 without requiring paid external LLM API keys during local testing; swapping in live LLM/embedding providers can be added behind the same service boundary.
