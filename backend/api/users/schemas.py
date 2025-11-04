from pydantic import BaseModel, EmailStr, field_validator


class UserBase(BaseModel):
	email: EmailStr


class UserCreate(UserBase):
	password: str
	
	@field_validator('password')
	@classmethod
	def password_strength(cls, v):
		if len(v) < 6:
			raise ValueError('password must be at least 6 characters')
		return v


class UserResponse(UserBase):
	id: int
	
	class Config:
		from_attributes = True


class SecretGuestApplication(BaseModel):
	motivation: str | None = None


class SecretGuestResponse(BaseModel):
	id: int
	application_status: str
	application_date: str
	experience_points: int
	level: int
	completed_audits: int
	reliability_score: float
	
	class Config:
		from_attributes = True


class LoginRequest(BaseModel):
	email: EmailStr
	password: str


class Token(BaseModel):
	access_token: str
	token_type: str
	user: UserResponse