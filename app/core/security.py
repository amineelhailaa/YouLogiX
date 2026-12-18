from datetime import UTC, datetime, timedelta
import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError

ALGORITHM = "HS256"
password_hasher = PasswordHash.recommended() #argon hasher version2



def hash_password(password: str)-> str:
    return password_hasher.hash(password)

def verify_password(password : str, password_hash: str)-> bool :
    return password_hasher.verify(password, password_hash)

def create_access_token(user_id : int)-> str:
    settings = get_settings()
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_minutes)
    payload = {
        "sub": str(user_id),
        "exp": expires_at
    }
    return jwt.encode(payload, settings.jwt_secret_key.get_secret_value(), algorithm=ALGORITHM)

def decode_access_token(token: str) -> int:
    try :
        payload = jwt.decode(
            token,
            get_settings().jwt_secret_key.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]}
        )
    except jwt.InvalidTokenError as error:
        raise UnauthorizedError("Invalid or expired token") from error
    return int(payload["sub"])
