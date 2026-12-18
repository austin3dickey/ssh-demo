# Download the Australian Shark-Incident Database (ASID) public version and load it into the
# host-only Postgres database. Run by setup_host.sh; safe to re-run (it replaces the table).
#
# Data: Riley MJ et al. (2022) The Australian Shark-Incident Database for quantifying temporal and
# spatial patterns of shark-human conflict. Scientific Data 9: 378. doi:10.1038/s41597-022-01453-9
# ASID Public Version v12, Taronga Conservation Society Australia, doi:10.5281/zenodo.24814427,
# licensed CC BY 4.0.

import getpass
import io
import re
from urllib.request import urlopen

import pandas as pd
from sqlalchemy import create_engine

ASID_URL = (
    "https://zenodo.org/api/records/24814427/files/"
    "Australian%20Shark-Incident%20Database%20Public%20Version%20-%20v12.csv/content"
)


def snake_case(name: str) -> str:
    return re.sub(r"[^0-9a-z]+", "_", name.lower()).strip("_")


with urlopen(ASID_URL) as response:
    raw = response.read()

incidents = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", low_memory=False)
incidents = incidents.dropna(axis="columns", how="all").dropna(subset=["UIN"])
incidents.columns = [snake_case(column) for column in incidents.columns]
incidents = incidents.astype({"uin": "int64", "incident_year": "Int64"})

engine = create_engine(f"postgresql+psycopg://{getpass.getuser()}@/sharks?host=/var/run/postgresql")
incidents.to_sql("incidents", engine, if_exists="replace", index=False)

print(f"Loaded {len(incidents)} incidents with {len(incidents.columns)} columns into sharks")
