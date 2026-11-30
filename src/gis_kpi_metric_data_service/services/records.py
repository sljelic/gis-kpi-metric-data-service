"""Session-owned upsert services for the three persisted Accelo entities."""

from sqlalchemy import inspect

from .. import models as m
from .base import CRUDService


class RecordService(CRUDService):
    def upsert(self, rows):
        attributes = {item.key for item in inspect(self.model).column_attrs}
        count = 0
        for raw in rows:
            values = dict(raw)
            if self.model is m.Issue:
                if "class" in values:
                    values["class_"] = values.pop("class")
                if "type" in values and "issue_type" not in values:
                    values["issue_type"] = values["type"]
            if self.model is m.ExtensionValue:
                values.setdefault("file_name", values.get("field_name"))
            values = {key: value for key, value in values.items() if key in attributes}
            if values.get("id") is None:
                raise ValueError(f"{self.model.__name__} requires a stable API id")
            self._save(values["id"], values)
            count += 1
        return count


class IssueUpsertService(RecordService):
    model = m.Issue


class ProgressionService(RecordService):
    model = m.IssueProgression


class ProfileValueService(RecordService):
    model = m.ExtensionValue


SERVICES = {
    "issues": IssueUpsertService,
    "issue_progressions": ProgressionService,
    "extension_values": ProfileValueService,
}
