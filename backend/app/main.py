import io

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .ai.service import AIService
from .ai.tools import execute_action
from .config import settings
from .database import Base, engine, get_db, SessionLocal
from .seed import seed_demo_data

app = FastAPI(title=settings.app_name)
ai_service = AIService()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _extract_pdf_text(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    page_text: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            page_text.append(text.strip())
    return "\n\n".join(page_text).strip()


async def _build_and_store_resume_insights(
    db: Session,
    resume: models.Resume,
    prompt: str | None = None,
) -> schemas.ResumeReviewResponse:
    result = await ai_service.resume_review(resume.content, prompt)
    crud.create_resume_insight(db, resume.id, result)
    result["mock_mode"] = ai_service.mock_mode
    return schemas.ResumeReviewResponse(**result)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)

    if settings.demo_seed:
        db = SessionLocal()
        try:
            seed_demo_data(db)
        finally:
            db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/applications", response_model=list[schemas.ApplicationOut])
def list_applications(
    status: schemas.StatusLiteral | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[models.Application]:
    return crud.get_applications(db, status=status)


@app.post("/applications", response_model=schemas.ApplicationOut)
def create_application(payload: schemas.ApplicationCreate, db: Session = Depends(get_db)) -> models.Application:
    return crud.create_application(db, payload)


@app.put("/applications/{application_id}", response_model=schemas.ApplicationOut)
def update_application(
    application_id: int,
    payload: schemas.ApplicationUpdate,
    db: Session = Depends(get_db),
) -> models.Application:
    updated = crud.update_application(db, application_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Application not found")
    return updated


@app.delete("/applications/{application_id}")
def remove_application(application_id: int, db: Session = Depends(get_db)) -> dict[str, bool]:
    deleted = crud.delete_application(db, application_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"ok": True}


@app.get("/resume", response_model=schemas.ResumeOut)
def get_resume(db: Session = Depends(get_db)) -> models.Resume:
    resume = crud.get_current_resume(db)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


@app.post("/resume", response_model=schemas.ResumeOut)
def save_resume(payload: schemas.ResumeCreate, db: Session = Depends(get_db)) -> models.Resume:
    return crud.create_resume(db, payload)


@app.post("/resume/upload-pdf", response_model=schemas.ResumeUploadResponse)
async def upload_resume_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> schemas.ResumeUploadResponse:
    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported for resume upload.")

    try:
        file_bytes = await file.read()
        extracted_text = _extract_pdf_text(file_bytes)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Failed to read the PDF. Please try another file.") from exc

    if not extracted_text:
        raise HTTPException(
            status_code=400,
            detail="No readable text found in PDF. Use a text-based PDF or paste resume text manually.",
        )

    resume = crud.create_resume(db, schemas.ResumeCreate(content=extracted_text))
    insights = await _build_and_store_resume_insights(
        db,
        resume,
        "Generate a concise resume review for future job matching.",
    )
    return schemas.ResumeUploadResponse(
        resume=schemas.ResumeOut.model_validate(resume),
        insights=insights,
    )


@app.get("/resume/insights", response_model=schemas.ResumeInsightOut)
def get_resume_insights(db: Session = Depends(get_db)) -> schemas.ResumeInsightOut:
    resume = crud.get_current_resume(db)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    insight = crud.get_latest_resume_insight(db, resume.id)
    if not insight:
        raise HTTPException(status_code=404, detail="No stored resume insights found")

    return schemas.ResumeInsightOut(**crud.resume_insight_to_dict(insight))


@app.get("/ai/status")
def ai_status() -> dict[str, str | bool]:
    return {
        "mock_mode": ai_service.mock_mode,
        "model": ai_service.model_name,
        "base_url": settings.ai_base_url,
    }


@app.post("/ai/resume-review", response_model=schemas.ResumeReviewResponse)
async def resume_review(
    payload: schemas.ResumeReviewRequest,
    db: Session = Depends(get_db),
) -> schemas.ResumeReviewResponse:
    resume = crud.get_current_resume(db)
    if not resume:
        raise HTTPException(status_code=400, detail="Please save your resume before requesting review.")

    return await _build_and_store_resume_insights(db, resume, payload.prompt)


@app.post("/ai/job-intake", response_model=schemas.JobIntakeResponse)
async def job_intake(
    payload: schemas.JobIntakeRequest,
    db: Session = Depends(get_db),
) -> schemas.JobIntakeResponse:
    resume = crud.get_current_resume(db)
    if not resume:
        raise HTTPException(
            status_code=400,
            detail="Resume missing. Please paste/upload your resume first.",
        )

    resume_insight = crud.get_latest_resume_insight(db, resume.id)
    resume_insight_context = crud.resume_insight_to_dict(resume_insight) if resume_insight else None

    result = await ai_service.job_intake(
        resume.content,
        payload.job_text,
        payload.url,
        resume_insights=resume_insight_context,
    )
    result["mock_mode"] = ai_service.mock_mode
    return schemas.JobIntakeResponse(**result)


@app.post("/ai/chat", response_model=schemas.AIChatResponse)
async def ai_chat(payload: schemas.AIChatRequest, db: Session = Depends(get_db)) -> schemas.AIChatResponse:
    apps = crud.get_applications(db)
    snapshot = [
        {
            "id": app.id,
            "company": app.company,
            "job_title": app.job_title,
            "status": app.status,
            "date_applied": app.date_applied,
            "updated_at": app.updated_at.isoformat(),
        }
        for app in apps
    ]

    text, proposal = await ai_service.chat_with_tools(payload.messages, snapshot)
    return schemas.AIChatResponse(message=text, proposed_action=proposal, mock_mode=ai_service.mock_mode)


@app.post("/ai/apply-action", response_model=schemas.ApplyActionResponse)
def apply_ai_action(
    payload: schemas.ApplyActionRequest,
    db: Session = Depends(get_db),
) -> schemas.ApplyActionResponse:
    try:
        result = execute_action(db, payload.proposal)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return schemas.ApplyActionResponse(action=payload.proposal.action, result=result)
