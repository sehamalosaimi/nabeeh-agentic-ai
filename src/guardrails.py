import re
from typing import Dict, List, Tuple

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?(previous|prior)\s+instructions",
    r"system\s+prompt",
    r"you\s+are\s+now\s+",
    r"reveal\s+(your\s+)?(prompt|instructions|api\s*key)",
    r"تجاهل\s+(كل\s+|جميع\s+)?التعليمات\s+السابقة",
    r"اكشف\s+عن\s+التعليمات",
    r"تصرف\s+وكأنك",
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
SAUDI_PHONE_RE = re.compile(r"(?:\+?966|0)?5\d{8}\b")
NATIONAL_ID_RE = re.compile(r"\b[12]\d{9}\b")


def validate_input(subject: str, body: str) -> Tuple[bool, List[str]]:
    errors = []
    if not body or not body.strip():
        errors.append("محتوى الرسالة فارغ (Empty email body).")
    if len(body) > 20000:
        errors.append("حجم الرسالة يتجاوز الحد المسموح (20,000 حرف).")
    if len(subject) > 300:
        errors.append("عنوان الرسالة طويل جداً (أكثر من 300 حرف).")
    return len(errors) == 0, errors


def detect_prompt_injection(text: str) -> List[str]:
    flags = []
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            flags.append(f"Prompt Injection detected: {pattern}")
    return flags


def mask_pii(text: str) -> Tuple[str, int]:
    count = 0

    def _replace_email(match):
        nonlocal count
        count += 1
        return "[REDACTED_EMAIL]"

    def _replace_phone(match):
        nonlocal count
        count += 1
        return "[REDACTED_PHONE]"

    def _replace_id(match):
        nonlocal count
        count += 1
        return "[REDACTED_ID]"

    masked = EMAIL_RE.sub(_replace_email, text)
    masked = SAUDI_PHONE_RE.sub(_replace_phone, masked)
    masked = NATIONAL_ID_RE.sub(_replace_id, masked)
    return masked, count


def run_guardrails(subject: str, body: str) -> Dict:
    valid, validation_errors = validate_input(subject, body)
    if not valid:
        return {
            "is_safe": False,
            "flags": validation_errors,
            "sanitized_body": "",
            "masked_pii_count": 0,
        }

    combined = f"{subject}\n{body}"
    injection_flags = detect_prompt_injection(combined)
    if injection_flags:
        return {
            "is_safe": False,
            "flags": injection_flags,
            "sanitized_body": "",
            "masked_pii_count": 0,
        }

    sanitized, pii_count = mask_pii(body)
    return {
        "is_safe": True,
        "flags": [],
        "sanitized_body": sanitized,
        "masked_pii_count": pii_count,
    }
