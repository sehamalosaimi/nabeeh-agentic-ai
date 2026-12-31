from typing import TypedDict, List, Dict, Any, Optional


class NabeehState(TypedDict):
    # المدخلات الأصلية
    raw_subject: str
    raw_body: str
    sender: str

    # نتائج الحماية (Guardrails)
    is_safe: bool
    security_flags: List[str]
    sanitized_body: str
    masked_pii_count: int

    # نتائج وكيل الفرز والتخطيط (Triage / Planner)
    category: str          # job_offer, admission, training, spam, general
    priority: str          # urgent, high, medium, low
    route: str             # process_with_deadline | simple_summary | blocked

    # نتائج وكيل الاستخراج والأدوات (Extractor / Worker)
    summary: str
    deadlines: List[Dict[str, Any]]
    action_items: List[str]
    tool_results: List[Dict[str, Any]]

    # نتائج وكيل المراجعة (Reviewer / Critic)
    review_passed: bool
    review_feedback: str
    retry_count: int

    # التتبع والمراقبة
    logs: List[str]
    status: str            # completed | blocked | error
