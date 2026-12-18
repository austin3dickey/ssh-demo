# SSHark Week: run line by line (Cmd/Ctrl+Enter) in a Positron window connected to the EC2 host.
# Postgres only listens on the host's localhost, so this only works from the host itself.

import getpass
import socket

import pandas as pd
from sqlalchemy import create_engine

socket.gethostname()

# Connect over the local Unix socket as the current OS user, so no password is needed
engine = create_engine(f"postgresql+psycopg://{getpass.getuser()}@/sharks?host=/var/run/postgresql")

# Every recorded shark bite in Australia since 1791, straight from the database
incidents = pd.read_sql_table("incidents", engine)
incidents

# Which activities are riskiest? Normalize the inconsistent casing in SQL.
by_activity = pd.read_sql(
    """
    SELECT
        lower(victim_activity) AS activity,
        count(*) AS incidents,
        round(100.0 * avg((lower(victim_injury) = 'fatal')::int), 1) AS pct_fatal
    FROM incidents
    WHERE victim_activity IS NOT NULL
    GROUP BY 1
    HAVING count(*) >= 20
    ORDER BY 2 DESC
    """,
    engine,
)
by_activity

# Incidents per decade, provoked vs. unprovoked
by_decade = pd.read_sql(
    """
    SELECT
        (incident_year / 10) * 10 AS decade,
        provoked_unprovoked,
        count(*) AS incidents
    FROM incidents
    WHERE incident_year >= 1900 AND provoked_unprovoked IS NOT NULL
    GROUP BY 1, 2
    ORDER BY 1, 2
    """,
    engine,
)
by_decade.pivot(index="decade", columns="provoked_unprovoked", values="incidents").plot.bar(
    stacked=True, title="Shark incidents in Australia per decade"
)
