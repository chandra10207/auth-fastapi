from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, PasswordChange, MessageResponse, AdminPasswordReset
from app.core.security import verify_password, hash_password
from app.core.dependencies import get_current_active_user, get_current_superuser

router = APIRouter(prefix="/users", tags=["Users"])


# ── Current user ───────────────────────────────────────────────────────────────

@router.get("/me", response_model=UserResponse, summary="Get current user profile")
async def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.patch("/me", response_model=UserResponse, summary="Update current user profile")
async def update_me(
    payload: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if payload.email and payload.email != current_user.email:
        existing = await db.execute(select(User).where(User.email == payload.email))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")
        current_user.email = payload.email

    if payload.full_name is not None:
        current_user.full_name = payload.full_name

    await db.flush()
    await db.refresh(current_user)
    return current_user


@router.post("/me/change-password", response_model=MessageResponse, summary="Change password")
async def change_password(
    payload: PasswordChange,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")

    if payload.current_password == payload.new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must differ from current")

    current_user.hashed_password = hash_password(payload.new_password)
    await db.flush()
    return MessageResponse(message="Password changed successfully")


@router.delete("/me", response_model=MessageResponse, summary="Delete own account")
async def delete_me(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    await db.delete(current_user)
    return MessageResponse(message="Account deleted successfully")


# ── Admin endpoints ────────────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=list[UserResponse],
    summary="[Admin] List all users",
    dependencies=[Depends(get_current_superuser)],
)
async def list_users(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="[Admin] Get user by ID",
    dependencies=[Depends(get_current_superuser)],
)
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.patch(
    "/{user_id}/activate",
    response_model=UserResponse,
    summary="[Admin] Activate or deactivate a user",
    dependencies=[Depends(get_current_superuser)],
)
async def set_active(user_id: str, is_active: bool, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = is_active
    await db.flush()
    await db.refresh(user)
    return user


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="[Admin] Delete a user",
    dependencies=[Depends(get_current_superuser)],
)
async def delete_user(user_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    await db.delete(user)
    return MessageResponse(message=f"User {user_id} deleted")


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="[Admin] Update a user",
    dependencies=[Depends(get_current_superuser)],
)
async def admin_update_user(user_id: str, payload: UserUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if payload.email and payload.email != user.email:
        existing = await db.execute(select(User).where(User.email == payload.email))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")
        user.email = payload.email

    if payload.full_name is not None:
        user.full_name = payload.full_name

    await db.flush()
    await db.refresh(user)
    return user


@router.post(
    "/{user_id}/reset-password",
    response_model=MessageResponse,
    summary="[Admin] Reset a user's password",
    dependencies=[Depends(get_current_superuser)],
)
async def admin_reset_password(user_id: str, payload: AdminPasswordReset, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.hashed_password = hash_password(payload.new_password)
    await db.flush()
    return MessageResponse(message="Password reset successfully")
