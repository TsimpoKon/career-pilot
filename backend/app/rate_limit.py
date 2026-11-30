from collections import deque
from threading import Lock
from time import monotonic
from fastapi import Request, HTTPException

_attempts = {}
_lock = Lock()

def limit_auth(request: Request):
    key = request.client.host if request.client else "unknown"
    now = monotonic()
    with _lock:
        for host in list(_attempts):
            if not _attempts[host] or _attempts[host][-1] <= now - 60:
                del _attempts[host]
        if key not in _attempts and len(_attempts) >= 10000:
            raise HTTPException(429, "Too many requests", headers={"Retry-After": "60"})
        attempts = _attempts.setdefault(key, deque())
        while attempts and attempts[0] <= now - 60:
            attempts.popleft()
        if len(attempts) >= 10:
            raise HTTPException(429, "Too many authentication attempts", headers={"Retry-After": "60"})
        attempts.append(now)
