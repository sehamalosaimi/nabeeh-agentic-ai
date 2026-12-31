import json
import os
import re
from typing import Dict, Any, List
from google import genai

from src.guardrails import run_guardrails
from src.logger import log_event, Timer
from src.state import NabeehState
from src.tools import calculate_days_remaining, save_reminder_to_db, send_n8n_webhook


def _call_gemini_json(prompt: str) -> Dict[str, Any] | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        return None
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        text = (response.text or "").strip()
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            return None
        return json.loads(match.group(0))
    except Exception:
        return None


def security_and_triage_agent(state: NabeehState) -> Dict[str, Any]:
    with Timer() as t:
        logs: List[str] = list(state.get("logs", []))
        guard = run_guardrails(state["raw_subject"], state["raw_body"])

        if not guard["is_safe"]:
            msg = f"Blocked by guardrails: {guard['flags']}"
            logs.append(log_event("GUARDRAIL_BLOCK", "TriageAgent", msg, {"flags": guard["flags"]}, t.elapsed_ms, "WARN"))
            return {
                "is_safe": False,
                "security_flags": guard["flags"],
                "sanitized_body": "",
                "masked_pii_count": 0,
                "category": "blocked",
                "priority": "low",
                "route": "blocked",
                "status": "blocked",
                "logs": logs,
            }

        sanitized_body = guard["sanitized_body"]
        combined_lower = f"{state['raw_subject']} {sanitized_body}".lower()

        llm_result = _call_gemini_json(
            f"""
            Classify this email and return JSON only with keys: category, priority.
            Allowed category: job_offer, admission, training, spam, general.
            Allowed priority: urgent, high, medium, low.
            Subject: {state['raw_subject']}
            Body: {sanitized_body}
            """
        )

        if llm_result and "category" in llm_result and "priority" in llm_result:
            category = llm_result["category"]
            priority = llm_result["priority"]
        else:
            if any(k in combined_lower for k in ["offer", "interview", "وظيفة", "مقابلة", "قبول"]):
                category = "job_offer"
                priority = "urgent"
            elif any(k in combined_lower for k in ["bootcamp", "sdaia", "academy", "دورة", "معسكر", "سدايا"]):
                category = "training"
                priority = "high"
            elif any(k in combined_lower for k in ["admission", "scholarship", "منحة", "قبول جامعي"]):
                category = "admission"
                priority = "high"
            elif any(k in combined_lower for k in ["win $", "free gift", "lottery", "ربحت"]):
                category = "spam"
                priority = "low"
            else:
                category = "general"
                priority = "medium"

        has_date = bool(re.search(r"\b202\d-\d{2}-\d{2}\b", sanitized_body))
        route = "process_with_deadline" if (has_date or priority in ["urgent", "high"]) else "simple_summary"

        logs.append(
            log_event(
                "TRIAGE_DONE",
                "TriageAgent",
                f"Category={category}, Priority={priority}, Route={route}, PII_masked={guard['masked_pii_count']}",
                {"category": category, "priority": priority, "route": route},
                t.elapsed_ms,
            )
        )

        return {
            "is_safe": True,
            "security_flags": [],
            "sanitized_body": sanitized_body,
            "masked_pii_count": guard["masked_pii_count"],
            "category": category,
            "priority": priority,
            "route": route,
            "logs": logs,
        }


def extractor_worker_agent(state: NabeehState) -> Dict[str, Any]:
    with Timer() as t:
        logs: List[str] = list(state.get("logs", []))
        body = state["sanitized_body"]
        subject = state["raw_subject"]

        dates_found = re.findall(r"\b202\d-\d{2}-\d{2}\b", body)
        deadlines: List[Dict[str, Any]] = []
        tool_results: List[Dict[str, Any]] = []

        for d in dates_found[:3]:
            calc = calculate_days_remaining(d)
            deadlines.append(calc)
            tool_results.append(calc)

        summary = body.strip().splitlines()[0][:220] if body.strip() else subject
        if state.get("review_feedback"):
            summary = f"[Refined] {summary} (مراجعة: {state['review_feedback']})"

        action_items = [
            f"مراجعة رسالة ({state['category']}) بعنوان: {subject}",
            "تأكيد الموعد النهائي وإضافة تنبيه في التقويم" if deadlines else "أرشفة أو متابعة عند الحاجة",
        ]

        if state["route"] == "process_with_deadline":
            primary_deadline = deadlines[0]["deadline"] if deadlines else "N/A"
            db_res = save_reminder_to_db(subject, state["category"], state["priority"], primary_deadline, summary)
            tool_results.append(db_res)

            webhook_res = send_n8n_webhook(
                {
                    "subject": subject,
                    "category": state["category"],
                    "priority": state["priority"],
                    "deadline": primary_deadline,
                    "summary": summary,
                }
            )
            tool_results.append(webhook_res)

        logs.append(
            log_event(
                "WORKER_DONE",
                "ExtractorWorkerAgent",
                f"Extracted {len(deadlines)} deadlines, executed {len(tool_results)} tools",
                {"deadlines_count": len(deadlines), "tools_used": [r.get("tool") for r in tool_results]},
                t.elapsed_ms,
            )
        )

        return {
            "summary": summary,
            "deadlines": deadlines,
            "action_items": action_items,
            "tool_results": tool_results,
            "logs": logs,
        }


def reviewer_critic_agent(state: NabeehState) -> Dict[str, Any]:
    with Timer() as t:
        logs: List[str] = list(state.get("logs", []))
        retry_count = state.get("retry_count", 0)

        summary_ok = bool(state.get("summary")) and len(state["summary"].strip()) >= 15
        deadline_ok = True
        if state["route"] == "process_with_deadline" and not state.get("deadlines") and retry_count < 1:
            deadline_ok = False

        passed = summary_ok and deadline_ok
        feedback = "مقبول ومطابق لمعايير نبيه." if passed else "الملخص قصير أو لم يتم التحقق من وجود موعد نهائي؛ أعد الصياغة."

        logs.append(
            log_event(
                "REVIEW_DONE",
                "ReviewerAgent",
                f"Passed={passed}, Retry={retry_count}",
                {"feedback": feedback},
                t.elapsed_ms,
            )
        )

        return {
            "review_passed": passed,
            "review_feedback": feedback,
            "retry_count": retry_count + (0 if passed else 1),
            "status": "completed" if passed else "retrying",
            "logs": logs,
        }
