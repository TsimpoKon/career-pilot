from contextlib import asynccontextmanager
from datetime import timezone
from .security import secret
from .rate_limit import limit_auth
from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from .models import User, Application
from .schemas import Credentials, ApplicationInput, ApplicationOutput
from .security import hash_password, verify_password, issue_token, read_token

@asynccontextmanager
async def lifespan(app):
    secret()
    yield

app = FastAPI(title="CareerPilot API", version="0.1.0", lifespan=lifespan)
bearer = HTTPBearer(auto_error=False)

def current_user(auth: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    try:
        user = db.get(User, read_token(auth.credentials)) if auth else None
    except (ValueError, KeyError, TypeError):
        user = None
    if not user:
        raise HTTPException(401, "Authentication required")
    return user

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/auth/register", status_code=201, dependencies=[Depends(limit_auth)])
def register(data: Credentials, db: Session = Depends(get_db)):
    user = User(email=data.email.lower(), password=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")
    return {"access_token": issue_token(user.id)}

@app.post("/auth/login", dependencies=[Depends(limit_auth)])
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": issue_token(user.id)}

@app.get("/applications", response_model=list[ApplicationOutput])
def list_applications(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Application).where(Application.user_id == user.id).order_by(Application.applied_on.desc(), Application.id.desc())).all()

@app.post("/applications", response_model=ApplicationOutput, status_code=201)
def create_application(data: ApplicationInput, user: User = Depends(current_user), db: Session = Depends(get_db)):
    values = data.model_dump()
    if values['interview_at']:
        values['interview_at'] = values['interview_at'].astimezone(timezone.utc)
    item = Application(user_id=user.id, **values)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def owned_item(item_id, user, db):
    item = db.get(Application, item_id)
    if not item or item.user_id != user.id:
        raise HTTPException(404, "Application not found")
    return item

@app.put("/applications/{item_id}", response_model=ApplicationOutput)
def update_application(item_id: int, data: ApplicationInput, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = owned_item(item_id, user, db)
    for key, value in data.model_dump().items():
        setattr(item, key, value.astimezone(timezone.utc) if key == 'interview_at' and value else value)
    db.commit()
    db.refresh(item)
    return item

@app.delete("/applications/{item_id}", status_code=204)
def delete_application(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(owned_item(item_id, user, db))
    db.commit()
    return Response(status_code=204)
