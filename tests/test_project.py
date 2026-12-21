from unittest.mock import patch

import pandas as pd
import requests

from app_model.covid_data import CovidData
from app_model.db import connect_database
from app_model.records import (add_record, check_new_row, count_records, country_exists, delete_record,
                               get_all_records, search_records, update_record)
from app_model.schema import create_user_table
from app_model.users import generate_hash, get_user, is_valid_hash, login_user, register_user
from fetch_data import get_data, tidy_data


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder, so tests never touch the real app.db."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    """A test database with three known countries in the records table."""
    conn = make_db(tmp_path)
    pd.DataFrame({
        "country": ["Aland", "Bland", "Cland"],
        "continent": ["Asia", "Europe", "Europe"],
        "cases": [100, 300, 200],
        "deaths": [10, 30, 20],
        "population": [1000, 3000, 2000],
    }).to_sql("records", conn, index=False)
    return conn


# ---- passwords and users ---------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False      # NOCASE: same name


def test_password_is_stored_as_a_hash_not_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    stored = get_user(conn, "anna")[2]
    assert "longenough1" not in stored
    assert stored.startswith("$2")                                      # bcrypt hashes start with $2


def test_same_password_gives_different_hashes_because_of_the_salt():
    first = generate_hash("longenough1")
    second = generate_hash("longenough1")
    assert first != second                                              # a new random salt each time
    assert is_valid_hash("longenough1", first) and is_valid_hash("longenough1", second)


def test_sql_injection_in_login_does_not_work(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    ok, _ = login_user(conn, "anna' OR '1'='1", "anything")
    assert ok is False                                                  # the ? placeholder treats it as plain text
    assert get_user(conn, "anna") is not None                           # and the table is still fine


def test_password_needs_a_letter_and_a_number(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "12345678")[0] is False          # numbers only
    assert register_user(conn, "anna", "abcdefgh")[0] is False          # letters only
    assert register_user(conn, "anna", "abcd1234")[0] is True


def test_username_that_is_too_short_is_refused(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "ab", "abcd1234")[0] is False


# ---- records: create, read, update, delete ---------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"country": "Dland", "continent": "Asia", "cases": 5, "deaths": 1, "population": 50})
    assert count_records(conn) == 4
    update_record(conn, 1, "cases", 999)
    assert get_all_records(conn).iloc[0]["cases"] == 999
    delete_record(conn, 1)
    assert count_records(conn) == 3


def test_update_of_a_missing_row_changes_nothing(tmp_path):
    conn = make_records(tmp_path)
    assert update_record(conn, 12345, "cases", 1) == 0                  # no row has that id
    assert list(get_all_records(conn)["cases"]) == [100, 300, 200]


def test_delete_removes_only_the_chosen_row(tmp_path):
    conn = make_records(tmp_path)
    delete_record(conn, 2)                                              # the WHERE keeps the other rows safe
    assert list(get_all_records(conn)["country"]) == ["Aland", "Cland"]


def test_search_rejects_an_unknown_column_name(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "cases; DROP TABLE records", "x")
        assert False, "should have raised ValueError"
    except ValueError:
        pass
    assert count_records(conn) == 3                                     # nothing was dropped


def test_country_exists_ignores_capital_letters(tmp_path):
    conn = make_records(tmp_path)
    assert country_exists(conn, "aLAND") is True
    assert country_exists(conn, "Zland") is False


def test_check_new_row_catches_bad_input():
    assert check_new_row("", 10, 1) == "Country cannot be empty."
    assert check_new_row("Aland", 10, 11) == "Deaths cannot be more than cases."
    assert check_new_row("Aland", 10, 10) is None                        # equal is allowed


# ---- the CovidData class ---------------------------------------------------------

def test_totals_and_death_rate(tmp_path):
    data = CovidData(make_records(tmp_path))
    assert data.total_cases() == 600
    assert data.total_deaths() == 60
    assert data.death_rate() == 10.0
    assert list(data.top_countries(1)["country"]) == ["Bland"]


def test_death_rate_with_no_cases_is_zero_not_a_crash(tmp_path):
    conn = make_records(tmp_path)
    conn.execute("DELETE FROM records")
    conn.commit()
    assert CovidData(conn).death_rate() == 0.0


# ---- fetching and cleaning the data ----------------------------------------------

def test_tidy_data_drops_rows_with_a_missing_or_empty_continent():
    raw = pd.DataFrame({
        "country": ["Aland", "Ship", "Ghostland"],
        "continent": ["Asia", "", None],
        "cases": [1, 2, 3], "deaths": [0, 0, 0], "population": [10, 0, 5],
    })
    assert list(tidy_data(raw)["country"]) == ["Aland"]


def test_get_data_returns_none_when_the_request_fails():
    with patch("fetch_data.requests.get", side_effect=requests.RequestException("no internet")):
        assert get_data("https://example.com", {}) is None              # handled, not a crash
