import json
import requests
from task2_inbox_agent.agent import triage_email, update_approval_streak
from task3_meeting_to_scope.scope_agent import extract_scope, diff_against_approved_baseline

BASE_URL = "http://127.0.0.1:8001"

def main():
    health = requests.get(f"{BASE_URL}/health", timeout=3.0).json()
    print("Task 1 Health:", json.dumps(health))

    emails = [
        {"id": "E-1", "category": "support", "body": "How do I update member directory settings?"},
        {"id": "E-2", "category": "refund", "body": "Please refund my invoice immediately."},
        {"id": "E-3", "category": "support", "body": "unknown feature request"},
    ]
    streak = 0
    for mail in emails:
        out = triage_email(mail, current_streak=streak, base_url=BASE_URL)
        if out.get("draft_reply") and not out.get("requires_human_review"):
            streak = update_approval_streak(streak, out["draft_reply"], out["draft_reply"], approved=True, quality_ok=True)
        else:
            streak = 0
        print("Task 2:", json.dumps(out))

    baseline = extract_scope([
        {"speaker": "Client", "timestamp": "01:10", "text": "Configure member signup form"},
    ], base_url=BASE_URL)["scope_items"]

    followup = extract_scope([
        {"speaker": "Client", "timestamp": "01:10", "text": "Configure member signup form"},
        {"speaker": "Client", "timestamp": "08:45", "text": "Maybe add a custom billing integration"},
    ], base_url=BASE_URL)["scope_items"]

    diff = diff_against_approved_baseline(baseline, followup)
    print("Task 3 Diff:", json.dumps(diff))

if __name__ == "__main__":
    main()
