import pandas as pd


def load_csv(conn, csv_path="DATA/raw.csv", table="records"):
    """Load the whole CSV into a table. Re-running rebuilds the table."""
    df = pd.read_csv(csv_path)
    df.to_sql(table, conn, if_exists="replace", index=False)  # to_sql commits for you
    return len(df)


def read_all(conn, table="records"):
    return pd.read_sql(f"SELECT * FROM {table}", conn)  # table name is ours, not user input


def _column_names(conn, table):
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    return [row[1] for row in cursor.fetchall()]


def search_records(conn, column, value, table="records"):
    """Rows where `column` equals `value`. ? protects the value, so the column is checked by hand."""
    if column not in _column_names(conn, table):
        raise ValueError(f"Unknown column: {column}")
    return pd.read_sql(
        f"SELECT * FROM {table} WHERE {column} = ?", conn, params=(value,)
    )


def delete_record(conn, rowid, table="records"):
    """No primary key on this table, so use SQLite's built-in rowid."""
    cursor = conn.cursor()
    cursor.execute(f"DELETE FROM {table} WHERE rowid = ?", (rowid,))
    conn.commit()
    return cursor.rowcount