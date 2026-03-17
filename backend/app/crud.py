import json
from typing import Any

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from . import models, schemas


def get_applications(db: Session, status: schemas.StatusLiteral | None = None) -> list[models.Application]:
    query = select(models.Application)
    if status:
        query = query.where(models.Application.status == status)
    query = query.order_by(desc(models.Application.updated_at))
    return list(db.scalars(query).all())


def create_application(db: Session, payload: schemas.ApplicationCreate) -> models.Application:
    application = models.Application(**payload.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def update_application(db: Session, application_id: int, payload: schemas.ApplicationUpdate) -> models.Application | None:
    application = db.get(models.Application, application_id)
    if not application:
        return None

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(application, key, value)

    db.commit()
    db.refresh(application)
    return application


def delete_application(db: Session, application_id: int) -> bool:
    application = db.get(models.Application, application_id)
    if not application:
        return False
    db.delete(application)
    db.commit()
    return True


def get_current_resume(db: Session) -> models.Resume | None:
    query = select(models.Resume).order_by(desc(models.Resume.created_at))
    return db.scalar(query)


def create_resume(db: Session, payload: schemas.ResumeCreate) -> models.Resume:
    resume = models.Resume(content=payload.content)
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def create_resume_insight(
    db: Session,
    resume_id: int,
    review_result: dict[str, Any],
) -> models.ResumeInsight:
    insight = models.ResumeInsight(
        resume_id=resume_id,
        summary=str(review_result.get("summary", "")),
        feedback_json=json.dumps(review_result.get("feedback", [])),
        ats_issues_json=json.dumps(review_result.get("ats_issues", [])),
        rewrite_suggestions_json=json.dumps(review_result.get("rewrite_suggestions", [])),
        ideal_job_types_json=json.dumps(review_result.get("ideal_job_types", [])),
    )
    db.add(insight)
    db.commit()
    db.refresh(insight)
    return insight


def get_latest_resume_insight(db: Session, resume_id: int) -> models.ResumeInsight | None:
    query = (
        select(models.ResumeInsight)
        .where(models.ResumeInsight.resume_id == resume_id)
        .order_by(desc(models.ResumeInsight.created_at))
    )
    return db.scalar(query)


def resume_insight_to_dict(insight: models.ResumeInsight) -> dict[str, Any]:
    def _parse_list(value: str) -> list[str]:
        try:
            raw = json.loads(value)
            if isinstance(raw, list):
                return [str(item) for item in raw]
            return []
        except json.JSONDecodeError:
            return []

    return {
        "id": insight.id,
        "resume_id": insight.resume_id,
        "summary": insight.summary,
        "feedback": _parse_list(insight.feedback_json),
        "ats_issues": _parse_list(insight.ats_issues_json),
        "rewrite_suggestions": _parse_list(insight.rewrite_suggestions_json),
        "ideal_job_types": _parse_list(insight.ideal_job_types_json),
        "created_at": insight.created_at,
    }


def append_notes(db: Session, application_id: int, note: str) -> models.Application | None:
    application = db.get(models.Application, application_id)
    if not application:
        return None

    existing = application.notes.strip() if application.notes else ""
    application.notes = f"{existing}\n{note}".strip() if existing else note
    db.commit()
    db.refresh(application)
    return application
