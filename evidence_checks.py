"""Reconcile proposed structured answers with explicit source statements."""
import re

DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")

def session_facts(messages):
    facts = {}
    for message in messages:
        lawyer = re.search(r"lawyer\s+(.+?)\s+is responsible", message, re.I)
        style = re.search(r"use (?:an? )?(.+?) for this matter", message, re.I)
        if lawyer:
            facts["responsible"] = lawyer[1]
        if style:
            facts["format"] = style[1]
    return facts

def reconcile(goal, documents, facts, evidence, rejected):
    if isinstance(facts.get("required_documents"), list):
        facts["required_documents"] = sorted(set(facts["required_documents"]))
    rule_sources = [d for d in documents if d["kind"] == "legal_source"]
    if rule_sources and "notice" in goal.lower():
        for doc in rule_sources:
            text = doc["text"].lower()
            duration = re.search(r"(\d+)\s+days?", text)
            if "notice" in text and duration:
                key = "exception_days" if "exception" in text else "notice_days"
                facts[key] = int(duration[1])
                if doc["id"] not in evidence:
                    evidence.append(doc["id"])
                if doc["id"] in rejected:
                    rejected.remove(doc["id"])
            elif "notice" not in text and doc["id"] in goal:
                if doc["id"] in evidence:
                    evidence.remove(doc["id"])
                if doc["id"] not in rejected:
                    rejected.append(doc["id"])
    else:
        facts.pop("notice_days", None)
        facts.pop("exception_days", None)
