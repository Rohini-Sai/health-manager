
import hashlib
import secrets
import hmac

from database import get_connection


def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()

    return password_hash, salt


def register_user(full_name, username, password):

    if not full_name.strip() or not username.strip():
        return False, "Name and username are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash, salt = hash_password(password)

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO users
            (full_name, username, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (full_name.strip(), username.strip(), password_hash, salt))

        connection.commit()
        return True, "Registration successful!"

    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return False, "Username already exists."

        return False, "Registration failed."

    finally:
        connection.close()


def authenticate_user(username, password):

    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT * FROM users WHERE username = ?
        """, (username.strip(),)).fetchone()

        if user is None:
            return None

        entered_hash, _ = hash_password(password, user["salt"])

        if hmac.compare_digest(
            entered_hash,
            user["password_hash"]
        ):
            return {
                "id": user["id"],
                "full_name": user["full_name"],
                "username": user["username"]
            }

        return None

    finally:
        connection.close()
