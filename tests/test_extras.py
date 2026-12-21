import pandas as pd

from app_model.db import connect_database
from app_model.login_guard import LoginGuard
from app_model.records import get_record


# ---- LoginGuard ----------------------------------------------------------------

def test_a_new_username_is_not_locked():
    guard = LoginGuard()
    assert guard.is_locked("anna") is False
    assert guard.attempts_left("anna") == 3


def test_locks_after_the_maximum_number_of_wrong_passwords():
    guard = LoginGuard(max_attempts=3)
    for _ in range(3):
        guard.record_failure("anna")
    assert guard.is_locked("anna") is True
    assert guard.attempts_left("anna") == 0                       # never goes below zero


def test_capital_letters_and_spaces_do_not_restart_the_count():
    guard = LoginGuard(max_attempts=3)
    guard.record_failure("anna")
    guard.record_failure("ANNA")
    guard.record_failure(" Anna ")
    assert guard.is_locked("anna") is True


def test_usernames_are_counted_separately():
    guard = LoginGuard(max_attempts=2)
    guard.record_failure("anna")
    guard.record_failure("anna")
    assert guard.is_locked("anna") is True
    assert guard.is_locked("ben") is False


def test_a_correct_login_resets_the_count():
    guard = LoginGuard(max_attempts=3)
    guard.record_failure("anna")
    guard.record_failure("anna")
    guard.reset("anna")
    assert guard.attempts_left("anna") == 3


# ---- get_record ----------------------------------------------------------------

def make_small_records(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    pd.DataFrame({
        "country": ["Aland", "Bland"], "continent": ["Asia", "Europe"],
        "cases": [100, 300], "deaths": [10, 30], "population": [1000, 3000],
    }).to_sql("records", conn, index=False)
    return conn


def test_get_record_returns_the_row_with_that_id(tmp_path):
    row = get_record(make_small_records(tmp_path), 2)
    assert list(row["country"]) == ["Bland"]
    assert list(row["row_id"]) == [2]


def test_get_record_is_empty_for_a_missing_id(tmp_path):
    assert get_record(make_small_records(tmp_path), 999).empty
