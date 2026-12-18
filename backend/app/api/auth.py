from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.auth import (
    password_hash,
    DUMMY_HASH,
    create_token,
    get_current_user
)
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)
class RegisterRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=100
    )
    email: EmailStr
    password: str = Field(
        min_length=12,
        max_length=128
    )
@router.post("/register", status_code=201)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    username = request.username.strip()
    if len(username) < 3:
        raise HTTPException(
            status_code=422,
            detail="Username is too short"
        )
    user = User(
        username=username,
        email=request.email.lower(),
        hashed_password=password_hash.hash(
            request.password
        ),
        is_active=True
    )
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username or email already registered"
        )
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email
    }
@router.post("/login")
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    if len(form.password) > 128:
        raise HTTPException(401, "Invalid username or password")
    user = db.query(User).filter_by(
        username=form.username
    ).first()
    stored_hash = (
        user.hashed_password
        if user is not None
        else DUMMY_HASH
    )
    valid_password = password_hash.verify(
        form.password,
        stored_hash
    )
    if (
        user is None
        or not user.is_active
        or not valid_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return {
        "access_token": create_token(user.id),
        "token_type": "bearer"
    }
@router.get("/me")
def profile(
    user: User = Depends(get_current_user)
):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email
    }
