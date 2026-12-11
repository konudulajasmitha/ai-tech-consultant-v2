import requests

HIGH_RISK_CATEGORIES = {"refund", "refunds", "legal", "security", "complaint", "serious_complaint"}

def query_knowledge_brain(question: str, base_url: str = "http://127.0.0.1:8001", timeout: float = 3.0) -> dict:
    try:
        res = requests.post(f"{base_url}/query", json={"question": question}, timeout=timeout)
        res.raise_for_status()
        return {"ok": True, "data": res.json()}
    except requests.RequestException as exc:
        return {"ok": False, "error": str(exc), "needs_human": True}

def update_approval_streak(current_streak: int, draft_text: str, sent_text: str | None, approved: bool, quality_ok: bool) -> int:
    if not approved or not quality_ok or sent_text is None:
        return 0
    if draft_text.strip() != sent_text.strip():
        return 0
    return current_streak + 1

def triage_email(email: dict, current_streak: int = 0, base_url: str = "http://127.0.0.1:8001") -> dict:
    category = email.get("category", "general").strip().lower()
    body = email.get("body", "").strip()
    kb = query_knowledge_brain(body, base_url=base_url)

    if not kb["ok"]:
        return {
            "email_id": email.get("id", "unknown"),
            "category": category,
            "draft_reply": None,
            "requires_human_review": True,
            "reason": "knowledge_brain_unavailable",
            "detail": kb["error"],
            "approval_streak": 0,
        }

    kb_data = kb["data"]
    needs_human = bool(kb_data.get("needs_human", False)) or (category in HIGH_RISK_CATEGORIES)
    auto_send_eligible = (not needs_human) and (current_streak >= 20)

    return {
        "email_id": email.get("id", "unknown"),
        "category": category,
        "draft_reply": f"Draft response based on sources {kb_data.get('sources', [])}: {kb_data.get('answer', '')}",
        "sources": kb_data.get("sources", []),
        "requires_human_review": needs_human or not auto_send_eligible,
        "auto_send_eligible": auto_send_eligible,
        "approval_streak": current_streak,
    }
