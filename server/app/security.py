import hashlib
from datetime import timedelta

SESSION_TTL = timedelta(days=1)

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()