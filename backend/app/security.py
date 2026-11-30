import hashlib
import hmac
import os
import secrets
import time
import base64
import json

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
    payload = base64.urlsafe_b64encode(json.dumps({"sub": user_id, "exp": int(time.time()) + 3600}).encode()).decode()
    return payload + "." + hmac.new(secret(), payload.encode(), hashlib.sha256).hexdigest()

def read_token(token):
    payload, signature = token.split(".")
    if not hmac.compare_digest(signature, hmac.new(secret(), payload.encode(), hashlib.sha256).hexdigest()):
        raise ValueError("Invalid signature")
    data = json.loads(base64.urlsafe_b64decode(payload))
    if data["exp"] <= time.time():
        raise ValueError("Expired token")
    return int(data["sub"])
