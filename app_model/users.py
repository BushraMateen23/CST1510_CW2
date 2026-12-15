import sqlite3
import bcrypt


def register_user(conn, username, password, role="user"):
    """Hash the password and add a user. Returns True, or False if the name is taken."""
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hashed, role),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:  # UNIQUE on username
        return False


def login_user(conn, username, password):
    """Return True if the username exists and the password matches its hash."""
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    if row is None:
        return False
    return bcrypt.checkpw(password.encode("utf-8"), row[0].encode("utf-8"))


def get_user_role(conn, username):
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    return row[0] if row else None


def migrate_users_from_file(conn, path="users.txt"):
    """Copy 'name,hash' lines from users.txt into the table. Safe to re-run."""
    cursor = conn.cursor()
    added = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            username, password_hash = line.split(",", 1)  # split once only
            cursor.execute("SELECT 1 FROM users WHERE username = ?", (username,))
            if cursor.fetchone() is None:
                cursor.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, password_hash),
                )
                added += 1
    conn.commit()
    return added
