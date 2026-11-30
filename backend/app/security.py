import hashlib
import hmac
import os
import secrets
import time
import jwt

def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return salt + ":" + digest

def verify_password(password, stored):
    salt, digest = stored.split(":")
    candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return hmac.compare_digest(candidate, digest)

def secret():
    value = os.environ.get("APP_SECRET", "")
    if len(value) < 32:
        raise RuntimeError("APP_SECRET must contain at least 32 characters")
    return value.encode()

def issue_token(user_id):
    return jwt.encode({"sub": str(user_id), "exp": int(time.time()) + 3600, "iat": int(time.time()), "iss": "careerpilot"}, secret(), algorithm="HS256")

def read_token(token):
    try:
        data = jwt.decode(token, secret(), algorithms=["HS256"], issuer="careerpilot", options={"require": ["sub", "exp", "iat", "iss"]})
        return int(data["sub"])
    except jwt.InvalidTokenError as exc:
        raise ValueError("Invalid token") from exc
