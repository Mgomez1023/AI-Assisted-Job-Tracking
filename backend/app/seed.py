import json

from sqlalchemy.orm import Session

from . import models


def seed_demo_data(db: Session) -> None:
    if db.query(models.Application).count() > 0:
        return

    demo_rows = [
        models.Application(
            company="Open Signals",
            job_title="Frontend Engineer",
            date_applied="2026-02-20",
            status="Applied",
            link="https://example.com/jobs/frontend-engineer",
            notes="Reached out to recruiter on LinkedIn.",
        ),
        models.Application(
            company="North Peak Analytics",
            job_title="Full Stack Engineer",
            date_applied="",
            status="Maybe Apply",
            link="https://example.com/jobs/full-stack-engineer",
            notes="Role asks for React + FastAPI.",
        ),
        models.Application(
            company="Vector Labs",
            job_title="Software Engineer II",
            date_applied="2026-02-15",
            status="Interviewing",
            link="https://example.com/jobs/swe2",
            notes="Phone screen complete; onsite pending.",
        ),
    ]

    demo_resume = models.Resume(
        content=(
            "Software engineer with 5 years building React, TypeScript, and Python services. "
            "Shipped analytics dashboards and automation tools in startup environments."
        )
    )

    db.add_all(demo_rows)
    db.add(demo_resume)
    db.flush()
    db.add(
        models.ResumeInsight(
            resume_id=demo_resume.id,
            summary="Strong fit for full-stack and frontend-heavy product teams.",
            feedback_json=json.dumps(
                [
                    "Highlight measurable impact in each experience bullet.",
                    "Add one concise professional summary at the top.",
                ]
            ),
            ats_issues_json=json.dumps(
                [
                    "Use consistent section headers.",
                    "Include missing keywords from target roles.",
                ]
            ),
            rewrite_suggestions_json=json.dumps(
                [
                    "Rewrite bullets to include outcomes and metrics.",
                    "Move core tech stack near top for quicker scan.",
                ]
            ),
            ideal_job_types_json=json.dumps(
                ["Full Stack Engineer", "Frontend Engineer", "Product Engineer"]
            ),
        )
    )
    db.commit()
