from datetime import datetime, timezone

import pytest
from gis_kpi_metric_data_service.models.adms.incident import Incident as IncidentModel
from gis_kpi_metric_data_service.schemas.incident import Incident
from gis_kpi_metric_data_service.services.incident import IncidentService
from pydantic import ValidationError
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session


def payload(identifier):
    return dict(
        incident_id=identifier,
        title=f"[{identifier}] incident",
        type_id=5,
        against_type="company",
        against_id=11,
        date_started=int(datetime(2026, 12, 7, tzinfo=timezone.utc).timestamp()),
    )


@pytest.mark.parametrize("identifier", ["I000000XXINCD", "000123", "123", 123])
def test_schema_serializes_text_identifiers(identifier):
    incident = Incident(**payload(identifier))
    assert incident.incident_id == str(identifier)
    assert incident.model_dump()["incident_id"] == str(identifier)


@pytest.mark.parametrize("identifier", ["", "   ", None, True, 12.5])
def test_invalid_identifiers_do_not_silently_become_external_ids(identifier):
    with pytest.raises(ValidationError):
        Incident(**payload(identifier))


def test_service_crud_and_pending_ids_preserve_external_identity_and_links():
    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def attach(conn, _):
        conn.execute("ATTACH DATABASE ':memory:' AS adms")

    IncidentModel.__table__.create(engine)
    with Session(engine) as session, session.begin():
        service = IncidentService(session)
        for identifier in ["I000000XXINCD", "000123", "123"]:
            service.create(payload(identifier))
        stamp = datetime(2026, 12, 7, tzinfo=timezone.utc)
        linked = service.mark_ingested("I000000XXINCD", 999, stamp)
        assert linked.issue_id == 999 and linked.incident_id == "I000000XXINCD"
        service.update("I000000XXINCD", {"description": "source updated"})
        assert service.getById("I000000XXINCD", for_update=True).issue_id == 999
        assert service.getById("000123").incident_id == "000123"
        assert service.getById(123).incident_id == "123"
        pending = service.pending_ids(stamp, datetime(2026, 12, 8, tzinfo=timezone.utc))
        assert set(pending) == {"000123", "123"}
        assert service.delete("000123")
        assert service.getById("000123") is None
        assert service.getById("123") is not None
    engine.dispose()
