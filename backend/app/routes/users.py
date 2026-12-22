"""HTTP routes for users."""

from fastapi import APIRouter

from app.models.user import User
from app.routes.dependencies import CurrentUser
from app.schemas.user import UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: CurrentUser) -> User:
    """Return the logged-in user."""
    return current_user
