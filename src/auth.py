"""Authentication helpers for college, student, and company users."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from pathlib import Path
from typing import Any

from src.database import get_connection, initialize_database
from src.validators import ValidationError

PBKDF2_ROUNDS = 25_000
ROLES = ("college", "student", "company")


def hash_password(password: str) -> str:
    """Return a salted PBKDF2 hash."""
    if not password or len(password) < 6:
        raise ValidationError("Password must be at least 6 characters.")
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ROUNDS,
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Return True when the password matches the stored hash."""
    try:
        salt, digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ROUNDS,
    ).hex()
    return hmac.compare_digest(candidate, digest)


def get_user_by_username(
    username: str,
    db_path: str | Path | None = None,
) -> dict[str, Any] | None:
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username.strip(),),
        ).fetchone()
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def create_user(
    username: str,
    password: str,
    role: str,
    display_name: str,
    email: str | None = None,
    student_id: int | None = None,
    company_name: str | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Create a portal user if the username is not already present."""
    initialize_database(db_path)
    normalized_role = role.strip().lower()
    if normalized_role not in ROLES:
        raise ValidationError("Role must be college, student, or company.")
    username = username.strip()
    if not username:
        raise ValidationError("Username is required.")
    existing = get_user_by_username(username, db_path=db_path)
    if existing is not None:
        return existing
    password_hash = hash_password(password)
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO users (
                username, password_hash, role, display_name, email, student_id, company_name
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                username,
                password_hash,
                normalized_role,
                display_name.strip(),
                email,
                student_id,
                company_name,
            ),
        )
        user_id = int(cursor.lastrowid)
        row = connection.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    return {key: row[key] for key in row.keys()}


def authenticate(
    username: str,
    password: str,
    role: str,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Validate credentials and return the matching user."""
    user = get_user_by_username(username, db_path=db_path)
    if user is None or int(user["is_active"]) != 1:
        raise ValidationError("Invalid username or password.")
    if user["role"] != role.strip().lower():
        raise ValidationError("This account is not registered for the selected portal.")
    if not verify_password(password, str(user["password_hash"])):
        raise ValidationError("Invalid username or password.")
    user.pop("password_hash", None)
    return user
