import os

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import migrate_users_from_file
from app_model.records import load_csv, read_all

conn = connect_database()          # connect ONCE, pass conn on
create_user_table(conn)

if os.path.exists("users.txt"):
    print("Users added:", migrate_users_from_file(conn, "users.txt"))

if os.path.exists("DATA/raw.csv"):
    print("Records loaded:", load_csv(conn, "DATA/raw.csv"))
    print(read_all(conn).head())

conn.close()
