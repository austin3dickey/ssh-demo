# SSHark Week: a Shiny app that queries the host-only Postgres database. Run it from Positron on
# the EC2 host; Positron forwards the port so the app shows up in the Viewer on the laptop.

import getpass

import matplotlib.pyplot as plt
import pandas as pd
from shiny import App, Inputs, Outputs, Session, render, ui
from sqlalchemy import create_engine, text

engine = create_engine(f"postgresql+psycopg://{getpass.getuser()}@/sharks?host=/var/run/postgresql")

STATES = ["All", "NSW", "QLD", "WA", "SA", "VIC", "TAS", "NT"]

STATE_FILTER = "(:state = 'All' OR upper(state) = :state)"

DECADE_QUERY = text(
    f"""
    SELECT (incident_year / 10) * 10 AS decade, count(*) AS incidents
    FROM incidents
    WHERE incident_year >= 1900 AND {STATE_FILTER}
    GROUP BY 1
    ORDER BY 1
    """
)

SPECIES_QUERY = text(
    f"""
    SELECT
        initcap(shark_common_name) AS shark,
        count(*) AS incidents,
        sum((lower(victim_injury) = 'fatal')::int) AS fatal
    FROM incidents
    WHERE shark_common_name IS NOT NULL AND {STATE_FILTER}
    GROUP BY 1
    ORDER BY 2 DESC
    """
)

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.input_select("state", "State", choices=STATES),
    ),
    ui.card(
        ui.card_header("Incidents per decade"),
        ui.output_plot("decades"),
    ),
    ui.card(
        ui.card_header("Sharks involved"),
        ui.output_data_frame("species"),
    ),
    title="SSHark Week",
)


def server(input: Inputs, output: Outputs, session: Session):
    @render.plot(alt="Bar chart of shark incidents per decade for the selected state")
    def decades():
        df = pd.read_sql(DECADE_QUERY, engine, params={"state": input.state()})
        fig, ax = plt.subplots()
        ax.bar(df["decade"].astype(str), df["incidents"])
        ax.set_ylabel("Incidents")
        ax.tick_params(axis="x", labelrotation=90)
        return fig

    @render.data_frame
    def species():
        return pd.read_sql(SPECIES_QUERY, engine, params={"state": input.state()})


app = App(app_ui, server)
