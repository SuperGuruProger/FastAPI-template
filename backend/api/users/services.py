from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import User
from .schemas import UserCreate
from core.auth import get_password_hash, verify_password


class UserService:
	@staticmethod
	async def create_user(session: AsyncSession, user_data: UserCreate) -> User:
		# Проверяем существующего пользователя
		stmt = select(User).where(User.email == user_data.email)
		result = await session.execute(stmt)
		if result.scalar_one_or_none():
			raise ValueError("User with this email already exists")
		
		user = User(
			email=str(user_data.email),
			hashed_password=get_password_hash(user_data.password)
		)
		
		session.add(user)
		await session.commit()
		await session.refresh(user)
		return user
	
	@staticmethod
	async def authenticate_user(session: AsyncSession, email: str, password: str) -> User | None:
		stmt = select(User).where(User.email == email)
		result = await session.execute(stmt)
		user = result.scalar_one_or_none()
		
		if not user or not verify_password(password, str(user.hashed_password)):
			return None
		return user
	
	@staticmethod
	async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
		stmt = select(User).where(User.id == user_id)
		result = await session.execute(stmt)
		return result.scalar_one_or_none()
	
	@staticmethod
	async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
		stmt = select(User).where(User.email == email)
		result = await session.execute(stmt)
		return result.scalar_one_or_none()