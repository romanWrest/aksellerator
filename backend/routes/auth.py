from fastapi import APIRouter, HTTPException, status
from models import UserCreate, UserLogin, UserResponse, Token
from auth import create_access_token, hash_password, verify_password
from database import get_database
from datetime import datetime

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    """Регистрация нового пользователя"""
    db = get_database()
    users_collection = db["users"]

    existing_user = await users_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email уже существует"
        )

    user_dict = {
        "email": user.email,
        "full_name": user.full_name,
        "hashed_password": hash_password(user.password),
        "created_at": datetime.utcnow(),
        "is_active": True
    }

    result = await users_collection.insert_one(user_dict)
    user_dict["_id"] = str(result.inserted_id)

    return UserResponse(
        id=str(result.inserted_id),
        email=user.email,
        full_name=user.full_name,
        created_at=user_dict["created_at"],
        is_active=user_dict["is_active"]
    )


@router.post("/login", response_model=Token)
async def login(user: UserLogin):
    """Вход пользователя"""
    db = get_database()
    users_collection = db["users"]

    db_user = await users_collection.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not db_user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Аккаунт деактивирован"
        )

    access_token = create_access_token(data={"sub": str(db_user["_id"])})
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_me(user_id: str = None):
    """Получение информации о текущем пользователе"""
    from auth import get_current_user
    from fastapi import Depends

    async def get_current_user_info(current_user_id: str = Depends(get_current_user)):
        db = get_database()
        users_collection = db["users"]

        from bson import ObjectId
        db_user = await users_collection.find_one({"_id": ObjectId(current_user_id)})

        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден"
            )

        return UserResponse(
            id=str(db_user["_id"]),
            email=db_user["email"],
            full_name=db_user["full_name"],
            created_at=db_user["created_at"],
            is_active=db_user.get("is_active", True)
        )

    return await get_current_user_info()
