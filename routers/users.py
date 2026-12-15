from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models
from database import get_db
from schemas import PostResponse, UserCreate, UserResponse, UserUpdate

router = APIRouter()

## Create User
@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(user: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    # db là một phiên làm việc (session) với cơ sở dữ liệu, được tạo ra từ hàm get_db() trong database.py. Nó cho phép chúng ta thực hiện các thao tác với cơ sở dữ liệu như thêm, sửa, xóa và truy vấn dữ liệu.
    # 
    result = await db.execute(
        select(models.User).where(models.User.username == user.username)
    )
    existing_user = result.scalars().first()  # Lấy người dùng đầu tiên từ kết quả truy vấn, nếu có
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user.username}' is already taken."
        )
    # Email uniqueness check
    result = await db.execute(
        select(models.User).where(models.User.email == user.email)
    )
    existing_email = result.scalars().first()  # Lấy email người dùng đầu tiên từ kết quả truy vấn, nếu có
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{user.email}' is already taken."
        )
    new_user = models.User(
        username=user.username,
        email=user.email,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)  # Làm mới đối tượng new_user để lấy dữ liệu
    return new_user
    # khi trả về new_user, FastAPI sẽ tự động chuyển đổi đối tượng SQLAlchemy này thành một đối tượng Pydantic (UserResponse) dựa trên cấu hình from_attributes=True trong model_config. Điều này giúp đảm bảo rằng dữ liệu trả về từ API sẽ tuân thủ theo cấu trúc và kiểu dữ liệu đã được định nghĩa trong schema. Nếu dữ liệu trả về không khớp với schema, FastAPI sẽ tự động trả về lỗi 500 Internal Server Error, giúp phát hiện sớm các vấn đề trong quá trình phát triển và bảo trì ứng dụng.

@router.get("/{user_id}", response_model=UserResponse) # response_model=UserResponse chỉ định kiểu dữ liệu trả về là một đối tượng UserResponse
async def get_user(user_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(
        select(models.User).where(models.User.id == user_id)
    )
    user = result.scalars().first()  # Lấy người dùng đầu tiên từ kết quả truy vấn, nếu có
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found."
        )
    return user


@router.get("/{user_id}/posts", response_model=list[PostResponse]) # response_model=list[PostResponse] chỉ định kiểu dữ liệu trả về là một danh sách các đối tượng PostResponse
async def get_user_posts(user_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(
        select(models.User).where(models.User.id == user_id)
    )
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found."
        )
    result = await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .where(models.Post.user_id == user_id)
        .order_by(models.Post.date_posted.desc()),
    )
    posts = result.scalars().all()
    return posts
    # return user.posts  # Trả về danh sách các bài viết của người dùng, FastAPI sẽ tự động chuyển đổi danh sách các đối tượng SQLAlchemy này thành một danh sách các đối


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user_update.username is not None and user_update.username != user.username:
        result = await db.execute(
            select(models.User).where(models.User.username == user_update.username),
        )
        existing_user = result.scalars().first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists",
            )

    if user_update.email is not None and user_update.email != user.email:
        result = await db.execute(
            select(models.User).where(models.User.email == user_update.email),
        )
        existing_email = result.scalars().first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

    if user_update.username is not None:
        user.username = user_update.username
    if user_update.email is not None:
        user.email = user_update.email
    if user_update.image_file is not None:
        user.image_file = user_update.image_file

    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    await db.delete(user)
    await db.commit()