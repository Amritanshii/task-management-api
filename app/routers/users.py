from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.user import UserResponse, UserUpdate, UserListResponse
from app.crud import user as crud_user
from app.core.deps import get_current_active_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


# ── Endpoint 5: Get current user profile ──────────────────────────────────────
@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_active_user)):
    """Return the authenticated user's profile."""
    return current_user


# ── Endpoint 6: Update current user profile ───────────────────────────────────
@router.put("/me", response_model=UserResponse)
def update_me(
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Update the authenticated user's name or password."""
    return crud_user.update_user(db, current_user, user_in)


# ── Endpoint 7: List all users (admin only) ───────────────────────────────────
@router.get("/", response_model=List[UserListResponse])
def list_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Admin: list all registered users."""
    return crud_user.get_all_users(db, skip=skip, limit=limit)


# ── Endpoint 8: Deactivate a user (admin only) ────────────────────────────────
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_user(
    user_id: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Admin: deactivate (soft-delete) a user account."""
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    crud_user.deactivate_user(db, user)
