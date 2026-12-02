from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_PASSWORD_LIST = Path(__file__).resolve().parents[2] / "seed" / "common_passwords.txt"

COMMON_PASSWORDS = frozenset(
    line.strip().lower()
    for line in _PASSWORD_LIST.read_text(encoding="utf-8").splitlines()
    if line.strip()
)

password_hasher = PasswordHasher(time_cost=2, memory_cost=19 * 1024, parallelism=1)

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(stored_hash: str, submitted_password: str) -> bool:
    try:
        password_hasher.verify(stored_hash, submitted_password)
        return True
    except VerifyMismatchError:
        return False

def is_common_password(password: str) -> bool:
    return password.lower() in COMMON_PASSWORDS