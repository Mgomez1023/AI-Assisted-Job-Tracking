from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .. import crud, models, schemas


class ListApplicationsPayload(BaseModel):
    status: schemas.StatusLiteral | None = None


class AddApplicationPayload(BaseModel):
    company: str = Field(min_length=1, max_length=255)
    job_title: str = Field(min_length=1, max_length=255)
    date_applied: str | None = None
    status: schemas.StatusLiteral = "Maybe Apply"
    link: str | None = None
    notes: str | None = None


class UpdateApplicationPayload(BaseModel):
    id: int
    company: str | None = Field(default=None, min_length=1, max_length=255)
    job_title: str | None = Field(default=None, min_length=1, max_length=255)
    date_applied: str | None = None
    status: schemas.StatusLiteral | None = None
    link: str | None = None
    notes: str | None = None


class AppendNotesPayload(BaseModel):
    id: int
    note: str = Field(min_length=1)


def _to_application_out(model_obj: models.Application) -> schemas.ApplicationOut:
    return schemas.ApplicationOut.model_validate(model_obj)


def execute_action(db: Session, proposal: schemas.AIAction) -> Any:
    if proposal.action == "list_applications":
        payload = ListApplicationsPayload.model_validate(proposal.payload)
        apps = crud.get_applications(db, status=payload.status)
        return [schemas.ApplicationOut.model_validate(app) for app in apps]

    if proposal.action == "add_application":
        payload = AddApplicationPayload.model_validate(proposal.payload)
        created = crud.create_application(db, schemas.ApplicationCreate(**payload.model_dump()))
        return _to_application_out(created)

    if proposal.action == "update_application":
        payload = UpdateApplicationPayload.model_validate(proposal.payload)
        update_data = payload.model_dump(exclude={"id"}, exclude_unset=True)
        updated = crud.update_application(db, payload.id, schemas.ApplicationUpdate(**update_data))
        if not updated:
            raise ValueError(f"Application with id={payload.id} was not found.")
        return _to_application_out(updated)

    if proposal.action == "append_notes":
        payload = AppendNotesPayload.model_validate(proposal.payload)
        updated = crud.append_notes(db, payload.id, payload.note)
        if not updated:
            raise ValueError(f"Application with id={payload.id} was not found.")
        return _to_application_out(updated)

    raise ValueError(f"Unsupported action: {proposal.action}")
