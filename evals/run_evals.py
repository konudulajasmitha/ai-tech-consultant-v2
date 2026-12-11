import time
from task2_inbox_agent.agent import query_knowledge_brain, triage_email, update_approval_streak
from task3_meeting_to_scope.scope_agent import extract_scope, diff_against_approved_baseline

BASE_URL = "http://127.0.0.1:8001"

def run_task1_evals() -> list[dict]:
    cases = [
        ("How do I configure custom domains?", False),
        ("How do I set up member signup forms?", False),
        ("How do I manage email templates?", False),
        ("How do I enable SSL certificates?", False),
        ("How do I configure payment gateways?", False),
        ("How do I export member data?", False),
        ("How do I customize navigation menus?", False),
        ("How do I set up SEO metadata?", False),
        ("How do I configure user roles?", False),
        ("How do I review webhook logs?", False),
        ("How do I schedule backups?", False),
        ("How do I configure two-factor auth?", False),
        ("How do I customize invoice layouts?", False),
        ("How do I set up API keys?", False),
        ("How do I filter analytics reports?", False),
        ("unknown undocumented endpoint", True),
        ("", True),
        ("unknown billing edge case", True),
        ("unknown mobile SDK feature", True),
        ("unknown legacy migration path", True),
        ("How do I test sandbox mode?", False),
    ]
    results = []
    for idx, (q, expect_human) in enumerate(cases, start=1):
        t0 = time.perf_counter()
        res = query_knowledge_brain(q, base_url=BASE_URL)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        actual_human = True if not res.get("ok") else bool(res["data"].get("needs_human", False))
        results.append({"id": f"T1-{idx:02d}", "passed": actual_human == expect_human, "latency_ms": ms})
    return results

def run_task2_evals() -> list[dict]:
    results = []
    for i in range(1, 13):
        t0 = time.perf_counter()
        out = triage_email({"id": f"M-{i}", "category": "support", "body": f"Support question {i}"}, current_streak=i - 1, base_url=BASE_URL)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        results.append({"id": f"T2-{i:02d}", "passed": not out["requires_human_review"], "latency_ms": ms})

    high_risk = ["refund", "legal", "security", "serious_complaint"]
    for idx, cat in enumerate(high_risk, start=13):
        t0 = time.perf_counter()
        out = triage_email({"id": f"M-{idx}", "category": cat, "body": f"Issue regarding {cat}"}, current_streak=25, base_url=BASE_URL)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        results.append({"id": f"T2-{idx:02d}", "passed": out["requires_human_review"] and not out["auto_send_eligible"], "latency_ms": ms})

    streak_checks = [
        update_approval_streak(5, "Draft A", "Draft A", True, True) == 6,
        update_approval_streak(5, "Draft A", "Edited A", True, True) == 0,
        update_approval_streak(5, "Draft A", "Draft A", False, True) == 0,
        update_approval_streak(5, "Draft A", "Draft A", True, False) == 0,
    ]
    for offset, ok in enumerate(streak_checks, start=17):
        results.append({"id": f"T2-{offset:02d}", "passed": ok, "latency_ms": 0.01})
    return results

def run_task3_evals() -> list[dict]:
    results = []
    for i in range(1, 11):
        t0 = time.perf_counter()
        out = extract_scope([{"speaker": "Client", "timestamp": f"0{i}:00", "text": f"Configure portal setting {i}"}], base_url=BASE_URL)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        results.append({"id": f"T3-{i:02d}", "passed": len(out["scope_items"]) == 1 and out["total_estimated_hours"] == 4, "latency_ms": ms})

    for j in range(11, 17):
        t0 = time.perf_counter()
        out = extract_scope([{"speaker": "Client", "timestamp": "10:00", "text": f"Maybe build custom integration {j}"}], base_url=BASE_URL)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        results.append({"id": f"T3-{j:02d}", "passed": len(out["ambiguities"]) == 1 and out["total_estimated_hours"] == 16, "latency_ms": ms})

    base = [{"item_id": "REQ-01", "client_quote": "Base item", "estimated_hours": 4}]
    for k in range(17, 22):
        follow = base + [{"item_id": f"REQ-0{k}", "client_quote": "Extra item", "estimated_hours": 8}]
        diff = diff_against_approved_baseline(base, follow)
        results.append({"id": f"T3-{k:02d}", "passed": len(diff["added_out_of_scope"]) == 1, "latency_ms": 0.05})
    return results

def main():
    suites = {"task1": run_task1_evals(), "task2": run_task2_evals(), "task3": run_task3_evals()}
    for name, items in suites.items():
        passed = sum(1 for r in items if r["passed"])
        avg_ms = round(sum(r["latency_ms"] for r in items) / max(len(items), 1), 2)
        print(f"{name}: {passed}/{len(items)} passed | avg_latency_ms={avg_ms}")

if __name__ == "__main__":
    main()
