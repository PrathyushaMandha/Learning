from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer

from app.config import Settings
from app.schemas import User


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")


def get_request_settings(request: Request) -> Settings:
    return request.app.state.settings


RequestSettings = Annotated[Settings, Depends(get_request_settings)]


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    settings: RequestSettings,
) -> User:
    if token == settings.admin_token:
        return User(username="admin", role="admin")
    if token == settings.teacher_token:
        return User(username="teacher", role="teacher")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )


CurrentUser = Annotated[User, Depends(get_current_user)]


async def require_admin(current_user: CurrentUser) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access is required",
        )
    return current_user


AdminUser = Annotated[User, Depends(require_admin)]
