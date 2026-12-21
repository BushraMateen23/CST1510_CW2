
import pandas as pd

from app_model.covid_data import CovidData
from app_model.db import connect_database


def make_covid(tmp_path):
    """A test database with four known rows, including a ship with no continent and population 0."""
    conn = connect_database(tmp_path / "test.db")
    pd.DataFrame({
        "country": ["Aland", "Bland", "Cland", "Ship"],
        "continent": ["Asia", "Europe", "Europe", None],
        "cases": [100, 300, 200, 50],
        "deaths": [10, 30, 20, 0],
        "population": [1000, 30000, 400, 0],
    }).to_sql("records", conn, index=False)
    return CovidData(conn)


def test_continent_names_are_sorted_and_skip_missing_ones(tmp_path):
    assert make_covid(tmp_path).continent_names() == ["Asia", "Europe"]


def test_filter_continent_keeps_only_that_continent(tmp_path):
    data = make_covid(tmp_path)
    data.filter_continent("Europe")
    assert data.total_cases() == 500                  # Bland + Cland only


def test_rate_is_cases_per_100000_people(tmp_path):
    top = make_covid(tmp_path).top_by_rate(1)
    assert list(top["country"]) == ["Cland"]
    assert top["cases_per_100k"].iloc[0] == 50000.0   # 200 / 400 * 100000


def test_rate_leaves_out_countries_with_population_zero(tmp_path):
    countries = list(make_covid(tmp_path).top_by_rate(10)["country"])
    assert "Ship" not in countries                    # no crash from dividing by zero
    assert countries == ["Cland", "Aland", "Bland"]   # biggest rate first
