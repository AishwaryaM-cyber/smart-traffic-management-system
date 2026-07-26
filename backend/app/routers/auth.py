from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr
from typing import Optional

router = APIRouter(prefix="/auth", tags=["Authentication"])

class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str
    role: Optional[str] = "driver"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

# Simulated in-memory user registry for fast demonstration
fake_users_db = {}

@router.post("/register", response_model=TokenResponse)
async def register_user(user_data: UserRegister):
    if user_data.email in fake_users_db:
        raise HTTPException(status_code=400, detail="Email already registered")

    user_id = len(fake_users_db) + 1
    user_obj = {
        "id": user_id,
        "email": user_data.email,
        "username": user_data.username,
        "role": user_data.role
    }
    fake_users_db[user_data.email] = {**user_obj, "password": user_data.password}

    return {
        "access_token": f"fake-jwt-token-user-{user_id}",
        "token_type": "bearer",
        "user": user_obj
    }

@router.post("/login", response_model=TokenResponse)
async def login_user(login_data: UserLogin):
    user = fake_users_db.get(login_data.email)
    if not user or user["password"] != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "access_token": f"fake-jwt-token-user-{user['id']}",
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "username": user["username"],
            "role": user["role"]
        }
    }

@router.get("/me")
async def get_current_user():
    return {
        "id": 1,
        "email": "driver@smarttraffic.ai",
        "username": "City Driver",
        "role": "driver"
    }
