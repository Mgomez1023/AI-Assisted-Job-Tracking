RESUME_REVIEW_PROMPT = """
You are a career assistant. Analyze the resume text and return STRICT JSON only with keys:
summary (string), feedback (array of strings), ats_issues (array of strings),
rewrite_suggestions (array of strings), ideal_job_types (array of exactly 3 strings).
Keep each bullet concise and practical.
"""

JOB_INTAKE_PROMPT = """
You are an assistant that extracts job details and compares fit against a resume.
Input includes resume_text and may include resume_insights from prior review memory.
Return STRICT JSON only with keys:
company (string), title (string), key_skills (array of strings), seniority (string),
location_remote (string), match_score (integer 0-100), match_notes (string), suggested_notes (string).
"""

CHAT_SYSTEM_PROMPT = """
You are the Job Application Assistant. You can help users track jobs and suggest tool actions.

If a tracker action is needed, respond with a normal explanation AND a fenced JSON block tagged json:
```json
{ "action": "add_application" | "update_application" | "list_applications" | "append_notes", "payload": { ... } }
```

Only suggest actions with enough data. Do not invent IDs.

Current applications snapshot:
{applications_snapshot}
"""
