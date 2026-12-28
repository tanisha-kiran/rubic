"""Typed response contracts shared by local model callers."""
def object_schema(properties, required):
    return {"type":"object", "properties":properties, "required":required, "additionalProperties":False}

STRING = {"type":"string"}
STRINGS = {"type":"array","items":STRING}
FACTS = object_schema({
    **{key:STRING for key in ("hearing","filing_deadline","responsible","format","proposed_date","due","summary")},
    "confirmed_hearing":{"type":["string","null"]},
    "required_documents":STRINGS, "notice_days":{"type":"integer"}, "exception_days":{"type":"integer"},
}, [])
ASSESSMENT = object_schema({"outcome":{"type":"string","enum":["success","abstained","needs_approval"]},
    "facts":FACTS, "evidence_ids":STRINGS, "rejected_evidence_ids":STRINGS},
    ["outcome","facts","evidence_ids","rejected_evidence_ids"])
PLAN = object_schema({"search_query":STRING},["search_query"])
REVIEW = object_schema({"concern":STRING,"followup_query":STRING},["concern","followup_query"])
FINDINGS = object_schema({"findings":{"type":"array","maxItems":3,"items":object_schema({"claim":STRING,"source_id":STRING},["claim","source_id"])},
                          "uncertainty":STRING},["findings","uncertainty"])
