import os

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import migrate_users_file
from app_model.records import load_csv, get_all_records

conn = connect_database()          # connect ONCE, pass conn on
create_user_table(conn)

if os.path.exists("DATA/users.txt"):
    print("Users added:", migrate_users_file(conn, "DATA/users.txt"))

if os.path.exists("DATA/raw.csv"):
    print("Records loaded:", load_csv(conn, "DATA/raw.csv"))
    print(get_all_records(conn).head())

conn.close()
