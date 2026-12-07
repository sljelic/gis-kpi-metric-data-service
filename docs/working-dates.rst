Working dates and open-ticket snapshots (2026-11-30)
====================================================

OP2 now requires **Type = GIS As-built, Class = QA as-builts**. OP3 remains
Type = GIS As-built, Class = Reactive. OP4 now requires **Type = Data Maintenance,
Class = Triage**. Matching is exact; no old category alias is used.

Metrics retain ``value`` in **seconds**, add ``working_days`` as the number of distinct
local calendar dates with any remaining counted working time, and store one
``datetime_calculated`` snapshot. This is the agreed touched-date definition:
2 counted hours on one date = 1 workday; separate remaining intervals/split shifts
on that date still count once. A fully excluded date counts zero. Midnight at the
end is exclusive. Holidays and the configured working calendar are applied first.
This is not elapsed calendar days or seconds / 28,800. Working hours = seconds / 3,600.

Open tickets (``date_resolved is null``) use the supplied calculation timestamp as
the effective end. Resolved tickets use their actual resolution time. The caller
passes a stable aware timestamp; it is normalized to whole seconds to match the
interval library. Retries with the same snapshot upsert the same metric row.
Source Issue DTOs are not mutated or falsely marked resolved. Exclusion/status
intervals are clipped to this effective end in both open and resolved cases.

Old metric rows keep ``working_days = null`` until recalculated. Do not backfill it
by dividing old seconds, because that cannot recover which dates contributed.
Publish/install the coordinated library releases before deploying jobs/reports:
``datetime-interval-calc==1.2.0``, ``gis-kpi-metric-data-service==1.3.0``, and
``issue-metric-calculator==1.3.0``. The distribution is **datetime-interval-calc**;
the established Python import remains ``datetime_interval_calculator``.

Persistence APIs and migrations
-------------------------------

``Metric.working_days`` is nullable nonnegative integer; seconds remain in ``value``.
``MetricService.create`` persists both fields with the timestamp under its existing
issue/title/calculation-time retry key. ``IssueService.get`` includes open tickets.
``services.records`` provides RecordService, IssueUpsertService, ProgressionService,
ProfileValueService and the SERVICES mapping; these preserve ID-based child-record
upserts and payload normalization formerly implemented inside jobs.
``IncidentService.pending_ids(start,end,references)`` encapsulates selection, while
``getById(id,for_update=True)`` returns a schema under a transaction-held row lock.
The caller still owns commit/rollback; services do not commit remote side effects.

**Existing jobs-managed databases:** run jobs ``alembic upgrade head``. Its merge
revision reconciles the two existing linkage histories, adds workdays and seeds
calendar reference data with ON CONFLICT DO NOTHING. Existing dates are preserved.

**Separate service-CLI databases:** run ``gis-kpi-metric-data-service upgrade head``.
Its 0002_working_days aligns legacy extension/incident/calendar schema from packaged
0001, adds workdays and seeds the same holidays. This migration drops legacy
extension columns already removed from the current models; review before applying
it to a service-CLI database. Do not mix the service and jobs revision histories on
the same database. A service-library install does not automatically run migrations.
Seeds remain on downgrade to avoid deleting user-maintained calendar entries.
