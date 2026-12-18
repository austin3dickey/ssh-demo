# Run line by line (Cmd/Ctrl+Enter) in a Positron window connected to the EC2 host.
# Postgres only listens on the host's localhost, so this only works from the host itself.

import getpass
import socket

import pandas as pd
from sqlalchemy import create_engine

socket.gethostname()

# Connect over the local Unix socket as the current OS user, so no password is needed
engine = create_engine(f"postgresql+psycopg://{getpass.getuser()}@/clinic?host=/var/run/postgresql")

# Row-level patient data: it stays on this host and only what we display reaches the laptop
patients = pd.read_sql_table("patients", engine)
patients

# De-identified summary that would be fine to export
monthly = pd.read_sql(
    """
    SELECT
        date_trunc('month', encounter_date)::date AS month,
        department,
        count(*) AS encounters,
        round(avg(charges), 2) AS mean_charges
    FROM encounters
    GROUP BY 1, 2
    ORDER BY 1, 2
    """,
    engine,
)
monthly

monthly.pivot(index="month", columns="department", values="encounters").plot(
    title="Encounters per month by department"
)
