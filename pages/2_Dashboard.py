
import streamlit as st

from app_model.covid_data import CovidData
from app_model.db import connect_database
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()

try:
    data = CovidData(conn)          # the class loads the table once
except Exception:                   # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# three numbers at the top
col1, col2, col3 = st.columns(3)
col1.metric("Total cases", f"{data.total_cases():,}")
col2.metric("Total deaths", f"{data.total_deaths():,}")
col3.metric("Death rate (%)", data.death_rate())

# chart 1: cases for each continent
st.subheader("Cases by continent")
st.bar_chart(data.by_continent()["cases"])

# chart 2: the user chooses how many countries to show
st.subheader("Countries with the most cases")
how_many = st.slider("How many countries?", 3, 20, 10)
st.bar_chart(data.top_countries(how_many).set_index("country")["cases"])

conn.close()
