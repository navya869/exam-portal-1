import os
from datetime import datetime, timedelta
from jose import jwt, JWTError
from dotenv import load_dotenv
from fastapi import Header, HTTPException

load_dotenv()
SECRET = os.getenv("JWT_SECRET", "dev-only-change-me")
ALGORITHM = "HS256"

def create_token(username: str):
    return jwt.encode({"sub": username, "exp": datetime.utcnow() + timedelta(hours=8)}, SECRET, algorithm=ALGORITHM)

def require_admin(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Administrator authentication required")
    try:
        payload = jwt.decode(authorization[7:], SECRET, algorithms=[ALGORITHM])
        if not payload.get("sub"):
            raise ValueError()
        return payload["sub"]
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired administrator session")
