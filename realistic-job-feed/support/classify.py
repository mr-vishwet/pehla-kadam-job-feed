#!/usr/bin/env python3
"""Pehla Kadam support-inbox tagger (Beep Gen AI task).

Reads support_messages_200.csv, tags every message with exactly one of the
8 intents from reply_policy.txt, and writes tagged_messages.csv
(message_id, intent, draft_reply, message_text).

Method: deterministic, priority-ordered phrase rules on the lowercased
message text. No LLM, no API calls, no cost. Rules are ordered so the
genuinely ambiguous overlaps resolve the way the policy means them:

  * stop / job-guarantee first: "after certificate will companies call me"
    is a job question, not a certificate question.
  * payment before course access: "paisa kat gaya but course nahi khula"
    and "UPI se pay kiya, amount deducted, access nahi mila" are about
    money debited, not about a locked module.
  * course access catches "module 3 locked even after payment?" because
    none of the payment phrases match "even after payment".

Any message matching zero rules, or rules from two intents, is reported as
low-confidence for manual review instead of being silently guessed.

Draft replies are NOT generated here: the 10 drafts in
tagged_messages.csv come from DRAFTS in drafts.py, written by hand against
reply_policy.txt (each under 60 words). Rerunning this script reproduces
the same tags; drafts are merged in from drafts.py.

Usage:  python3 classify.py
"""
import csv
import json
import re
import sys
from collections import Counter

INTENTS = [
    "payment_failed",
    "refund_request",
    "certificate_not_received",
    "login_issue",
    "course_access",
    "price_question",
    "job_guarantee_question",
    "stop_messages",
]

# (intent, [phrases]) checked in this order; first intent with a hit wins.
RULES = [
    ("stop_messages", [
        "stop sending messages", "stop sending", "unsubscribe",
        "mat bhejo", "remove my number",
        "stop",  # bare STOP / "stop pls" — checked as a whole word below
    ]),
    ("job_guarantee_question", [
        "job milegi", "placement guarantee", "job guarantee",
        "companies call me", "internship dilwaoge",
    ]),
    ("payment_failed", [
        "paisa kat gaya", "payment failed", "money debited",
        "transaction failed", "amount gone", "amount deducted",
        "upi se pay", "paid 249", "payment pending",
    ]),
    ("certificate_not_received", [
        "certificate",
    ]),
    ("refund_request", [
        "refund", "cancel my order", "return my money",
        "bought by mistake",
    ]),
    ("login_issue", [
        "otp", "login", "logout", "forgot password",
        "reset email", "user not found",
    ]),
    ("course_access", [
        "videos are not loading", "module 3 locked", "module locked",
        "course khul nahi raha", "audio missing",
        "find my purchased course", "course nahi khula",
    ]),
    ("price_question", [
        "price", "discount", "emi", "mehenga", "1499",
    ]),
]

STOP_WORD = re.compile(r"\bstop\b")


def classify(text):
    """Return (intent or None, matched_phrases, hit_intents)."""
    t = text.lower()
    hits = {}
    for intent, phrases in RULES:
        matched = []
        for p in phrases:
            if p == "stop":
                if STOP_WORD.search(t):
                    matched.append(p)
            elif p in t:
                matched.append(p)
        if matched:
            hits[intent] = matched
    if not hits:
        return None, [], []
    # Priority order is the order of RULES; first hit wins.
    for intent, _ in RULES:
        if intent in hits:
            return intent, hits[intent], list(hits)
    return None, [], list(hits)


def main():
    rows = list(csv.DictReader(open("support_messages_200.csv", encoding="utf-8")))
    assert len(rows) == 200, f"expected 200 rows, got {len(rows)}"
    try:
        from drafts import DRAFTS
    except ImportError:
        DRAFTS = {}

    out, low_conf, counts = [], [], Counter()
    for r in rows:
        intent, matched, hit_intents = classify(r["message"])
        if intent is None or len(hit_intents) > 1:
            low_conf.append({
                "message_id": r["message_id"],
                "message": r["message"],
                "hit_intents": hit_intents,
                "matched": matched,
                "assigned": intent,
            })
        assert intent in INTENTS, f"{r['message_id']}: no intent for {r['message']!r}"
        counts[intent] += 1
        out.append({
            "message_id": r["message_id"],
            "intent": intent,
            "draft_reply": DRAFTS.get(r["message_id"], ""),
            "message_text": r["message"],
        })

    with open("tagged_messages.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["message_id", "intent", "draft_reply", "message_text"])
        w.writeheader()
        w.writerows(out)

    # Sheet-spec file: only the 3 columns the task asked for.
    with open("sheet_ready.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["message_id", "intent", "draft_reply"])
        w.writeheader()
        for o in out:
            w.writerow({k: o[k] for k in ("message_id", "intent", "draft_reply")})

    print("tagged:", len(out))
    print("per-intent counts:")
    for intent in INTENTS:
        print(f"  {intent}: {counts[intent]}")
    print("draft replies:", sum(1 for o in out if o["draft_reply"]))
    print("low-confidence / multi-hit messages:", len(low_conf))
    for lc in low_conf:
        print("  LOW:", json.dumps(lc, ensure_ascii=False))
    if low_conf:
        with open("low_confidence.json", "w", encoding="utf-8") as f:
            json.dump(low_conf, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
