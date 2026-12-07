"""ADMS incident data including its remote Accelo issue identity."""

from pydantic import Field, field_validator

from .base import Schema


def normalize_incident_id(value):
    """Preserve external text IDs; accept legacy integer callers without coercing floats."""
    if type(value) is int:
        return str(value)
    if isinstance(value, str) and value.strip():
        return value
    raise ValueError("Incident ID must be a nonempty string or legacy integer")


class Incident(Schema):
    incident_id: str = Field(min_length=1)

    @field_validator("incident_id", mode="before")
    @classmethod
    def validate_incident_id(cls, value):
        return normalize_incident_id(value)

    title: str
    type_id: int
    against_type: str
    against_id: int
    issue_id: int | None = Field(default=None, gt=0)
    date_created_in_accelo: int | None = None
    standing: str | None = None
    status_id: int | None = None
    affiliation_id: int | None = None
    date_started: int | None = None
    date_due: int | None = None
    description: str | None = None
    class_id: int | None = None
    assignee: int | None = None
    priority_id: int | None = None
