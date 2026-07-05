from pydantic import BaseModel
from uuid import UUID


class SignupRequest(BaseModel):
    email: str
    password: str
    display_name: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    display_name: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    display_name: str

    model_config = {"from_attributes": True}
