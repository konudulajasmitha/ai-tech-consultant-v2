import requests

FEASIBILITY_LABELS = (
    "existing_configuration",
    "existing_feature_with_limitation",
    "potential_custom_development",
    "needs_clarification",
)

def check_feasibility(requirement_text: str, base_url: str = "http://127.0.0.1:8001", timeout: float = 3.0) -> dict:
    try:
        res = requests.post(f"{base_url}/query", json={"question": requirement_text}, timeout=timeout)
        res.raise_for_status()
        payload = res.json()
        if payload.get("needs_human", False):
            return {
                "classification": "needs_clarification",
                "estimated_hours": 0,
                "sources": payload.get("sources", []),
                "needs_human": True,
            }
        lowered = requirement_text.lower()
        if "custom" in lowered or "plugin" in lowered or "integration" in lowered:
            return {
                "classification": "potential_custom_development",
                "estimated_hours": 16,
                "sources": payload.get("sources", []),
                "needs_human": False,
            }
        return {
            "classification": "existing_configuration",
            "estimated_hours": 4,
            "sources": payload.get("sources", []),
            "needs_human": False,
        }
    except requests.RequestException as exc:
        return {
            "classification": "needs_clarification",
            "estimated_hours": 0,
            "sources": [],
            "needs_human": True,
            "error": str(exc),
        }

def extract_scope(transcript_items: list[dict], base_url: str = "http://127.0.0.1:8001") -> dict:
    items = []
    ambiguities = []

    for idx, entry in enumerate(transcript_items, start=1):
        speaker = entry.get("speaker", "Unknown")
        timestamp = entry.get("timestamp", "00:00")
        text = entry.get("text", "").strip()
        lowered = text.lower()

        is_ambiguous = any(token in lowered for token in ("maybe", "tbd", "not sure", "sometime", "or maybe"))
        feasibility = check_feasibility(text, base_url=base_url)

        if is_ambiguous or feasibility["classification"] == "needs_clarification":
            ambiguities.append({
                "item_id": f"REQ-{idx:02d}",
                "speaker": speaker,
                "timestamp": timestamp,
                "quote": text,
                "reason": "ambiguous_or_missing_kb_evidence",
            })

        items.append({
            "item_id": f"REQ-{idx:02d}",
            "speaker": speaker,
            "timestamp": timestamp,
            "client_quote": text,
            "feasibility": feasibility["classification"],
            "estimated_hours": feasibility["estimated_hours"],
            "sources": feasibility["sources"],
            "needs_human": feasibility["needs_human"],
        })

    return {
        "scope_items": items,
        "ambiguities": ambiguities,
        "total_estimated_hours": sum(i["estimated_hours"] for i in items),
    }

def diff_against_approved_baseline(approved_baseline: list[dict], followup_items: list[dict]) -> dict:
    baseline_map = {item["item_id"]: item for item in approved_baseline}
    followup_map = {item["item_id"]: item for item in followup_items}

    added = [item for item_id, item in followup_map.items() if item_id not in baseline_map]
    removed = [item for item_id, item in baseline_map.items() if item_id not in followup_map]
    changed = []

    for item_id, new_item in followup_map.items():
        if item_id in baseline_map:
            old_item = baseline_map[item_id]
            if old_item.get("estimated_hours") != new_item.get("estimated_hours") or old_item.get("client_quote") != new_item.get("client_quote"):
                changed.append({
                    "item_id": item_id,
                    "before_hours": old_item.get("estimated_hours"),
                    "after_hours": new_item.get("estimated_hours"),
                    "out_of_scope_flag": new_item.get("estimated_hours", 0) > old_item.get("estimated_hours", 0),
                })

    return {
        "added_out_of_scope": added,
        "removed": removed,
        "changed": changed,
    }
