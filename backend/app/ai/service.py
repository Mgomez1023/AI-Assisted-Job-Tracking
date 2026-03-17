import json
import re
from typing import Any

from .client import AIProvider, MockProvider, OpenAICompatibleProvider
from .parser import parse_json_block, parse_json_object, strip_json_block
from .prompts import CHAT_SYSTEM_PROMPT, JOB_INTAKE_PROMPT, RESUME_REVIEW_PROMPT
from ..config import settings
from ..schemas import AIAction, ChatMessage


class AIService:
    def __init__(self) -> None:
        if settings.ai_api_key:
            self.provider: AIProvider = OpenAICompatibleProvider(
                api_key=settings.ai_api_key,
                base_url=settings.ai_base_url,
                model=settings.ai_model,
            )
        else:
            self.provider = MockProvider()

    @property
    def mock_mode(self) -> bool:
        return self.provider.mock_mode

    @property
    def model_name(self) -> str:
        return settings.ai_model

    async def resume_review(self, resume_text: str, prompt: str | None = None) -> dict[str, Any]:
        if self.mock_mode:
            return self._mock_resume_review(resume_text)

        user_payload = {
            "resume_text": resume_text,
            "extra_prompt": prompt or "",
        }
        messages = [
            {"role": "system", "content": RESUME_REVIEW_PROMPT},
            {"role": "user", "content": json.dumps(user_payload)},
        ]

        raw = await self.provider.chat(messages, temperature=0.1)
        parsed = parse_json_object(raw)
        if not parsed:
            return self._mock_resume_review(resume_text)

        return {
            "summary": str(parsed.get("summary", "Resume review generated.")),
            "feedback": self._ensure_string_list(parsed.get("feedback"), fallback=["Add measurable impact in bullets."]),
            "ats_issues": self._ensure_string_list(
                parsed.get("ats_issues"),
                fallback=["Use consistent section headers for ATS parsing."],
            ),
            "rewrite_suggestions": self._ensure_string_list(
                parsed.get("rewrite_suggestions"),
                fallback=["Rewrite one bullet with clear metric + outcome."],
            ),
            "ideal_job_types": self._ensure_string_list(
                parsed.get("ideal_job_types"),
                fallback=["Full Stack Engineer", "Frontend Engineer", "Platform Engineer"],
            )[:3],
        }

    async def job_intake(
        self,
        resume_text: str,
        job_text: str,
        url: str | None = None,
        resume_insights: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if self.mock_mode:
            return self._mock_job_intake(resume_text, job_text, url, resume_insights)

        user_payload = {
            "resume_text": resume_text,
            "resume_insights": resume_insights or {},
            "job_text": job_text,
            "url": url or "",
        }
        messages = [
            {"role": "system", "content": JOB_INTAKE_PROMPT},
            {"role": "user", "content": json.dumps(user_payload)},
        ]

        raw = await self.provider.chat(messages, temperature=0.1)
        parsed = parse_json_object(raw)
        if not parsed:
            return self._mock_job_intake(resume_text, job_text, url, resume_insights)

        score = parsed.get("match_score", 60)
        try:
            score_value = int(score)
        except (TypeError, ValueError):
            score_value = 60
        score_value = max(0, min(100, score_value))

        return {
            "company": str(parsed.get("company", "Unknown Company")),
            "title": str(parsed.get("title", "Unknown Title")),
            "key_skills": self._ensure_string_list(parsed.get("key_skills"), fallback=[]),
            "seniority": str(parsed.get("seniority", "Not specified")),
            "location_remote": str(parsed.get("location_remote", "Not specified")),
            "match_score": score_value,
            "match_notes": str(parsed.get("match_notes", "Fit score generated from provided text.")),
            "suggested_notes": str(
                parsed.get(
                    "suggested_notes",
                    "Captured by AI intake from pasted job description.",
                )
            ),
        }

    async def chat_with_tools(
        self,
        messages: list[ChatMessage],
        applications_snapshot: list[dict[str, Any]],
    ) -> tuple[str, AIAction | None]:
        if self.mock_mode:
            return self._mock_chat(messages)

        system_prompt = CHAT_SYSTEM_PROMPT.format(
            applications_snapshot=json.dumps(applications_snapshot, default=str)[:6000]
        )

        provider_messages = [{"role": "system", "content": system_prompt}] + [
            {"role": item.role, "content": item.content} for item in messages
        ]

        raw = await self.provider.chat(provider_messages, temperature=0.2)
        action_payload = parse_json_block(raw)
        text = strip_json_block(raw)

        if not action_payload:
            return raw.strip(), None

        try:
            action = AIAction.model_validate(action_payload)
            clean_text = text if text else "I suggested an action below."
            return clean_text, action
        except Exception:
            return raw.strip(), None

    def _mock_resume_review(self, resume_text: str) -> dict[str, Any]:
        words = len(re.findall(r"\w+", resume_text))
        has_metrics = bool(re.search(r"\b\d+%|\b\d+\b", resume_text))

        feedback = [
            "Lead with a 2-3 line summary tailored to target roles.",
            "Group skills into categories (Frontend, Backend, Cloud, Data).",
            "Prioritize recent projects and remove low-impact bullets.",
        ]
        if not has_metrics:
            feedback.append("Add metrics to accomplishments (%, $, latency, users).")

        return {
            "summary": f"Resume analyzed in mock mode ({words} words).",
            "feedback": feedback,
            "ats_issues": [
                "Use standard headings: Experience, Skills, Education.",
                "Avoid tables/images that ATS systems may ignore.",
            ],
            "rewrite_suggestions": [
                "Rephrase bullets as: action + technology + measurable result.",
                "Example: Built React dashboard reducing report prep time by 40%.",
            ],
            "ideal_job_types": ["Full Stack Engineer", "Frontend Engineer", "Product Engineer"],
        }

    def _mock_job_intake(
        self,
        resume_text: str,
        job_text: str,
        url: str | None = None,
        resume_insights: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        company = self._extract_field(job_text, ["company", "organization"]) or "Unknown Company"
        title = self._extract_field(job_text, ["title", "role", "position"]) or "Software Engineer"

        common_skills = [
            skill
            for skill in ["Python", "FastAPI", "React", "TypeScript", "SQL", "AWS", "Docker"]
            if skill.lower() in job_text.lower()
        ]

        resume_lower = resume_text.lower()
        overlap = sum(1 for skill in common_skills if skill.lower() in resume_lower)
        score = min(95, 45 + overlap * 10 + min(len(common_skills), 3) * 5)

        note_lines = ["Captured via AI mock mode from pasted job text."]
        if resume_insights and resume_insights.get("summary"):
            note_lines.append("Match included stored resume insight memory.")
        if url:
            note_lines.append(f"Source URL: {url}")

        return {
            "company": company,
            "title": title,
            "key_skills": common_skills,
            "seniority": "Mid-level",
            "location_remote": "Remote/Hybrid not clearly specified",
            "match_score": score,
            "match_notes": "Score is heuristic based on skill keyword overlap with resume.",
            "suggested_notes": " ".join(note_lines),
        }

    def _mock_chat(self, messages: list[ChatMessage]) -> tuple[str, AIAction | None]:
        latest_user = next((m.content for m in reversed(messages) if m.role == "user"), "")
        lower = latest_user.lower()

        if "list" in lower and "application" in lower:
            return (
                "I can fetch your tracker rows. Apply this change to run the list action.",
                AIAction(action="list_applications", payload={}),
            )

        if "add" in lower and "application" in lower:
            return (
                "I drafted an add action from your message. Confirm to create the row.",
                AIAction(
                    action="add_application",
                    payload={
                        "company": "New Company",
                        "job_title": "Software Engineer",
                        "status": "Maybe Apply",
                    },
                ),
            )

        return (
            "Mock mode is active. Ask me to list applications, add an application, update a status, or append notes.",
            None,
        )

    @staticmethod
    def _extract_field(text: str, field_names: list[str]) -> str | None:
        for name in field_names:
            pattern = re.compile(rf"{name}\s*[:\-]\s*(.+)", re.IGNORECASE)
            match = pattern.search(text)
            if match:
                value = match.group(1).strip()
                return value[:100]
        return None

    @staticmethod
    def _ensure_string_list(value: Any, fallback: list[str]) -> list[str]:
        if isinstance(value, list):
            cleaned = [str(item).strip() for item in value if str(item).strip()]
            if cleaned:
                return cleaned
        return fallback
