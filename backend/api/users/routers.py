from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
import datetime

from core.database import db_helper
from core.security import get_current_user, get_current_active_user
from core.auth import create_access_token
from .models import User
from .schemas import (
	UserCreate, UserResponse, Token, LoginRequest
)
from .services import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
	"/register",
	response_model=UserResponse,
	summary="Регистрация нового пользователя",
	description="Создание нового аккаунта пользователя"
)
async def register(
		user_data: UserCreate,
		session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
	try:
		user = await UserService.create_user(session, user_data)
		return user
	except ValueError as e:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail=str(e)
		)


@router.post(
	"/login",
	response_model=Token,
	summary="Вход в систему",
	description="Аутентификация пользователя и получение JWT токена"
)
async def login(
		session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
		form_data: OAuth2PasswordRequestForm = Depends(),
):
	user = await UserService.authenticate_user(session, form_data.username, form_data.password)
	if not user:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Incorrect email or password",
			headers={"WWW-Authenticate": "Bearer"},
		)
	
	access_token_expires = datetime.timedelta(minutes=30)
	access_token = create_access_token(
		data={"sub": user.email, "user_id": user.id},
		expires_delta=access_token_expires
	)
	
	return {
		"access_token": access_token,
		"token_type": "bearer",
		"user": user
	}


@router.post(
	"/login-json",
	response_model=Token,
	summary="Вход в систему (JSON)",
	description="Альтернативный вход через JSON body"
)
async def login_with_json(
		login_data: LoginRequest,
		session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
):
	user = await UserService.authenticate_user(session, login_data.email, login_data.password)
	if not user:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail="Incorrect email or password",
			headers={"WWW-Authenticate": "Bearer"},
		)
	
	access_token_expires = datetime.timedelta(minutes=30)
	access_token = create_access_token(
		data={"sub": user.email, "user_id": user.id},
		expires_delta=access_token_expires
	)
	
	return {
		"access_token": access_token,
		"token_type": "bearer",
		"user": user
	}


@router.get(
	"/me",
	response_model=UserResponse,
	summary="Информация о текущем пользователе",
	description="Получение информации о текущем аутентифицированном пользователе"
)
async def get_current_user_info(
		current_user: Annotated[User, Depends(get_current_active_user)],
):
	return current_user