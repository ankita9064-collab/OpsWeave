import hashlib
import json
import secrets
from pathlib import Path

USERS_FILE = Path("database/users.json")

def _load_users() -> dict:
    if not USERS_FILE.exists():
        return {}
    try:
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}

def _save_users(users: dict) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")

def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return digest, salt

def register_user(name: str, email: str, password: str) -> tuple[bool, str]:
    email = email.strip().lower()
    if not name.strip() or not email or len(password) < 6:
        return False, "Name, email, and a password (min 6 chars) are required."
    users = _load_users()
    if email in users:
        return False, "An account with this email already exists."
    pw_hash, salt = _hash_password(password)
    users[email] = {"name": name.strip(), "email": email, "hash": pw_hash, "salt": salt}
    _save_users(users)
    return True, "Account created successfully! Please sign in."

def verify_user(email: str, password: str) -> dict | None:
    email = email.strip().lower()
    users = _load_users()
    user = users.get(email)
    if not user:
        return None
    pw_hash, _ = _hash_password(password, user["salt"])
    if secrets.compare_digest(pw_hash, user["hash"]):
        return {"name": user["name"], "email": user["email"]}
    return None
