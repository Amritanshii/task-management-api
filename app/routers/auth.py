from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.schemas.token import Token, TokenRefresh
from app.crud import user as crud_user
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ── Endpoint 1: Register ─────────────────────────────────────────────────────
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account."""
    existing = crud_user.get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user = crud_user.create_user(db, user_in)
    return user


# ── Endpoint 2: Login ─────────────────────────────────────────────────────────
@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Login with email + password; returns access and refresh tokens."""
    user = crud_user.get_user_by_email(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")

    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    # Store refresh token (rotation)
    crud_user.set_refresh_token(db, user, refresh_token)

    return Token(access_token=access_token, refresh_token=refresh_token)


# ── Endpoint 3: Refresh Token ─────────────────────────────────────────────────
@router.post("/refresh", response_model=Token)
def refresh_token(body: TokenRefresh, db: Session = Depends(get_db)):
    """Issue a new access + refresh token pair (refresh token rotation)."""
    payload = decode_token(body.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    user_id = payload.get("sub")
    user = crud_user.get_user_by_id(db, user_id)

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    # Validate stored token matches (rotation check)
    if user.refresh_token != body.refresh_token:
        # Possible token reuse — invalidate all tokens
        crud_user.set_refresh_token(db, user, None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token reuse detected — please log in again",
        )

    new_access = create_access_token(data={"sub": str(user.id)})
    new_refresh = create_refresh_token(data={"sub": str(user.id)})
    crud_user.set_refresh_token(db, user, new_refresh)

    return Token(access_token=new_access, refresh_token=new_refresh)


# ── Endpoint 4: Logout ────────────────────────────────────────────────────────
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(body: TokenRefresh, db: Session = Depends(get_db)):
    """Invalidate the refresh token (logout)."""
    payload = decode_token(body.refresh_token)
    if payload:
        user_id = payload.get("sub")
        user = crud_user.get_user_by_id(db, user_id)
        if user:
            crud_user.set_refresh_token(db, user, None)
