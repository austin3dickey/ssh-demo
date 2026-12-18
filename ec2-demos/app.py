# Shiny app that queries the host-only Postgres database. Run it from Positron on the EC2 host;
# Positron forwards the port so the app shows up in the Viewer on the laptop.

import getpass

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from shiny import App, Inputs, Outputs, Session, render, ui
from sqlalchemy import create_engine, text

engine = create_engine(f"postgresql+psycopg://{getpass.getuser()}@/clinic?host=/var/run/postgresql")

DEPARTMENTS = ["Emergency", "Primary Care", "Cardiology", "Orthopedics", "Pulmonology"]

MONTHLY_QUERY = text(
    """
    SELECT date_trunc('month', encounter_date)::date AS month, count(*) AS encounters
    FROM encounters
    WHERE department = :department
    GROUP BY 1
    ORDER BY 1
    """
)

TOP_DIAGNOSES_QUERY = text(
    """
    SELECT
        d.description AS diagnosis,
        count(*) AS encounters,
        round(avg(e.charges), 2) AS mean_charges
    FROM encounters e
    JOIN diagnoses d ON d.code = e.diagnosis_code
    WHERE e.department = :department
    GROUP BY 1
    ORDER BY 2 DESC
    """
)

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.input_select("department", "Department", choices=DEPARTMENTS),
    ),
    ui.card(
        ui.card_header("Encounters per month"),
        ui.output_plot("monthly"),
    ),
    ui.card(
        ui.card_header("Diagnoses"),
        ui.output_data_frame("diagnoses"),
    ),
    title="Clinic encounters (synthetic data)",
)


def server(input: Inputs, output: Outputs, session: Session):
    @render.plot(alt="Line chart of encounters per month for the selected department")
    def monthly():
        df = pd.read_sql(MONTHLY_QUERY, engine, params={"department": input.department()})
        fig, ax = plt.subplots()
        ax.plot(df["month"], df["encounters"])
        ax.set_ylabel("Encounters")
        ax.set_ylim(bottom=0)
        locator = mdates.MonthLocator(bymonth=[1, 7])
        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        return fig

    @render.data_frame
    def diagnoses():
        return pd.read_sql(TOP_DIAGNOSES_QUERY, engine, params={"department": input.department()})


app = App(app_ui, server)
