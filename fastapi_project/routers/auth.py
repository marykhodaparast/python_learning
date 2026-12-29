from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from password_hashing_lab import register_user, login_user
from schemas.user import UserRegister, UserLogin

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register")
def create_user(user_data: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=f"Not a unique username'"
        )
    else:
        stored_hash = register_user(user_data.password)
        new_user = User(username=user_data.username, password_hash=stored_hash)

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {"id": new_user.id, "username": new_user.username}


@router.post("/login")
def login_user_endpoint(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == user_data.username).first()
    if user is None or user.password_hash is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    is_valid = login_user(user_data.password, user.password_hash)

    if is_valid is False:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    return {"id": user.id, "username": user.username}
