from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import User
from schemas.schema import RefreshTokenSchema, UserResponseSchema, UserSchema
from security import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    get_user_from_token,
    hash_password,
    verify_password,
)

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/")
def home(current_user: User = Depends(get_current_user)):
    return {
        "message": "You're authenticated",
        "user": UserResponseSchema.model_validate(current_user),
    }


@auth_router.post("/create_user", status_code=status.HTTP_201_CREATED)
def create_user(user: UserSchema, db: Session = Depends(get_db)):
    existing_user = (
        db.query(User)
        .filter(or_(User.email == user.email, User.username == user.username))
        .first()
    )
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email or username already registered",
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hash_password(user.password),
    )
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Email or username already registered",
        )
    db.refresh(new_user)
    return {
        "message": "User created successfully",
        "user": UserResponseSchema.model_validate(new_user),
    }


@auth_router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    existing_user = db.query(User).filter_by(email=form_data.username.strip().lower()).first()
    if not existing_user or not verify_password(form_data.password, existing_user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not existing_user.active:
        raise HTTPException(status_code=403, detail="Inactive user")

    token = create_access_token(data={"sub": existing_user.email})
    refresh_token = create_refresh_token(data={"sub": existing_user.email})
    return {
        "access_token": token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@auth_router.post("/refresh_token")
def refresh_token(
    payload: RefreshTokenSchema,
    db: Session = Depends(get_db),
):
    user = get_user_from_token(payload.refresh_token, db, expected_type="refresh")
    new_access_token = create_access_token(data={"sub": user.email})
    return {"access_token": new_access_token, "token_type": "bearer"}