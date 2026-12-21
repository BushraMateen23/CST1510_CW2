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

# the user can look at one continent or at everything
choice = st.selectbox("Show data for", ["All continents"] + data.continent_names())
if choice != "All continents":
    data.filter_continent(choice)

# three numbers at the top
col1, col2, col3 = st.columns(3)
col1.metric("Total cases", f"{data.total_cases():,}")
col2.metric("Total deaths", f"{data.total_deaths():,}")
col3.metric("Death rate (%)", data.death_rate())

# chart 1: cases for each continent
st.subheader("Cases by continent")
st.bar_chart(data.by_continent()["cases"])

# the user chooses how many countries to show in the next two charts
how_many = st.slider("How many countries?", 3, 20, 10)

# chart 2: the biggest totals
st.subheader("Countries with the most cases")
st.bar_chart(data.top_countries(how_many).set_index("country")["cases"])

# chart 3: the biggest totals compared with the size of the country
st.subheader("Cases per 100,000 people")
st.caption("A fairer comparison, because a big country has more cases just by being big. Countries with a population of 0 are left out.")
st.bar_chart(data.top_by_rate(how_many).set_index("country")["cases_per_100k"])

conn.close()
