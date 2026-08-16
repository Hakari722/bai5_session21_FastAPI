from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
import security

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email đã được sử dụng")

    new_user = User(
        email=data.email,
        hashed_password=security.hash_password(data.password),
        full_name=data.full_name,
        role="student",
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    generic_error = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Email hoặc mật khẩu không chính xác"
    )

    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise generic_error

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Tài khoản bị khóa do nhập sai quá 5 lần")

    if not security.verify_password(data.password, user.hashed_password):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.is_active = False
        db.commit()
        raise generic_error

    user.failed_login_attempts = 0
    db.commit()

    token = security.create_access_token(data={
        "sub": user.email,
        "user_id": user.id,
        "role": user.role
    })

    return {"access_token": token, "token_type": "bearer", "expires_in": 1800}