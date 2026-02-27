from fastapi import APIRouter, Depends, status
from app.models.schemas import UserCreate
from app.models.domain import User
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.exceptions import BaseCustomException

router = APIRouter()

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate):
    # Check if user exists
    existing_user = await User.find_one(User.email == user_in.email)
    if existing_user:
        raise BaseCustomException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user_in.password)
    user = User(email=user_in.email, hashed_password=hashed_password)
    await user.insert()
    
    # Generate token
    access_token = create_access_token(subject=str(user.id))
    return {
        "success": True,
        "data": {
            "access_token": access_token,
            "token_type": "bearer"
        }
    }

@router.post("/login", status_code=status.HTTP_200_OK)
async def login(user_in: UserCreate):
    # Verify user exists
    user = await User.find_one(User.email == user_in.email)
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise BaseCustomException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    
    # Generate token
    access_token = create_access_token(subject=str(user.id))
    return {
        "success": True,
        "data": {
            "access_token": access_token,
            "token_type": "bearer"
        }
    }
