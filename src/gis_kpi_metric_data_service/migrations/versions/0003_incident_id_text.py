"""Store external ADMS incident IDs as lossless text.

Existing numeric IDs become their decimal strings; IDs such as I000000XXINCD
and numeric-looking strings with leading zeroes must never be cast to integers.
The separate Accelo issue_id and other numeric columns remain bigint.
"""

import sqlalchemy as sa
from alembic import op

revision = "0003_incident_id_text"
down_revision = "0002_working_days"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        "incident",
        "incident_id",
        schema="adms",
        existing_type=sa.BigInteger(),
        type_=sa.String(),
        postgresql_using="incident_id::text",
        server_default=None,
    )


def downgrade():
    # Reject lossy/colliding/overflowing conversions before changing the type.
    # CASE protects the numeric cast from nonnumeric or excessively long IDs.
    op.execute("""DO $$ BEGIN
        IF EXISTS (
            SELECT 1 FROM adms.incident WHERE CASE
              WHEN incident_id ~ '^-?(0|[1-9][0-9]*)$'
                   AND incident_id <> '-0' AND length(incident_id) <= 20
              THEN incident_id::numeric NOT BETWEEN -9223372036854775808 AND 9223372036854775807
              ELSE TRUE END
        ) THEN
            RAISE EXCEPTION 'Cannot downgrade ADMS incident IDs to bigint without data loss; retain text IDs';
        END IF;
    END $$""")
    op.alter_column(
        "incident",
        "incident_id",
        schema="adms",
        existing_type=sa.String(),
        type_=sa.BigInteger(),
        postgresql_using="incident_id::bigint",
    )
