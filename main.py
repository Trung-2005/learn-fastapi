from typing import Annotated

from fastapi import Depends, FastAPI, Request, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

import models
from database import Base, engine, get_db
from schemas import PostCreate, PostResponse, UserCreate, UserResponse

Base.metadata.create_all(bind=engine) # Tạo tất cả các bảng trong cơ sở dữ liệu dựa trên các mô hình đã định nghĩa trong SQLAlchemy

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static") # thư mục static chứa các file tĩnh như CSS, JS, hình ảnh

app.mount("/media", StaticFiles(directory="media"), name="media") # thư mục media chứa các file media như hình ảnh, video

templates = Jinja2Templates(directory="templates") # thư mục templates chứa các file HTML




@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post))
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "home.html",
        {"posts": posts, "title": "Home"},
    )

@app.get("/posts/{post_id}", include_in_schema=False)
def post_page(request: Request, post_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if post:
        title = post.title[:20]
        return templates.TemplateResponse(request, "post.html", {"post": post, "title": title})
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Post with id {post_id} not found"
    )

## user_posts_page
@app.get("/users/{user_id}/posts", include_in_schema=False, name="user_posts")
def user_posts_page(
    request: Request,
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    result = db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
        )

    # result = db.execute(select(models.Post).where(models.Post.user_id == user_id))
    # posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "user_posts.html",
        {"posts": user.posts, "user": user, "title": f"{user.username}'s Posts"},
    )


@app.get(
    "/api/users",
    response_model=list[UserResponse]) # response_model=list[PostResponse] chỉ định kiểu dữ liệu trả về là một danh sách các đối tượng PostResponse
def get_users():
    pass

## Create User
@app.post(
    "/api/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(user: UserCreate, db: Annotated[Session, Depends(get_db)]):
    # db là một phiên làm việc (session) với cơ sở dữ liệu, được tạo ra từ hàm get_db() trong database.py. Nó cho phép chúng ta thực hiện các thao tác với cơ sở dữ liệu như thêm, sửa, xóa và truy vấn dữ liệu.
    # 
    result = db.execute(
        select(models.User).where(models.User.username == user.username)
    )
    existing_user = result.scalars().first()  # Lấy người dùng đầu tiên từ kết quả truy vấn, nếu có
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user.username}' is already taken."
        )
    # Email uniqueness check
    result = db.execute(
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
    db.commit()
    db.refresh(new_user)  # Làm mới đối tượng new_user để lấy dữ liệu
    return new_user
    # khi trả về new_user, FastAPI sẽ tự động chuyển đổi đối tượng SQLAlchemy này thành một đối tượng Pydantic (UserResponse) dựa trên cấu hình from_attributes=True trong model_config. Điều này giúp đảm bảo rằng dữ liệu trả về từ API sẽ tuân thủ theo cấu trúc và kiểu dữ liệu đã được định nghĩa trong schema. Nếu dữ liệu trả về không khớp với schema, FastAPI sẽ tự động trả về lỗi 500 Internal Server Error, giúp phát hiện sớm các vấn đề trong quá trình phát triển và bảo trì ứng dụng.

@app.get("/api/users/{user_id}", response_model=UserResponse) # response_model=UserResponse chỉ định kiểu dữ liệu trả về là một đối tượng UserResponse
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(
        select(models.User).where(models.User.id == user_id)
    )
    user = result.scalars().first()  # Lấy người dùng đầu tiên từ kết quả truy vấn, nếu có
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found."
        )
    return user


@app.get("/api/users/{user_id}/posts", response_model=list[PostResponse]) # response_model=list[PostResponse] chỉ định kiểu dữ liệu trả về là một danh sách các đối tượng PostResponse
def get_user_posts(user_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(
        select(models.User).where(models.User.id == user_id)
    )
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found."
        )
    return user.posts  # Trả về danh sách các bài viết của người dùng, FastAPI sẽ tự động chuyển đổi danh sách các đối tượng SQLAlchemy này thành một danh sách các đối


# response_model đóng vai trò như một biện pháp bảo vệ, giúp đảm bảo rằng dữ liệu trả về từ API sẽ tuân thủ theo cấu trúc và kiểu dữ liệu đã được định nghĩa trong schema. Nếu dữ liệu trả về không khớp với schema, FastAPI sẽ tự động trả về lỗi 500 Internal Server Error, giúp phát hiện sớm các vấn đề trong quá trình phát triển và bảo trì ứng dụng.
@app.get("/api/posts", response_model=list[PostResponse]) # response_model=list[PostResponse] chỉ định kiểu dữ liệu trả về là một danh sách các đối tượng PostResponse
def get_posts(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post))
    posts = result.scalars().all()
    return posts


## Create Post
@app.post(
    "/api/posts",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(post: PostCreate, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.User).where(models.User.id == post.user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {post.user_id} not found",
        )

    new_post = models.Post(
        title=post.title,
        content=post.content,
        user_id=post.user_id,
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@app.get("/api/posts/{post_id}", response_model=PostResponse) # response_model=PostResponse chỉ định kiểu dữ liệu trả về là một đối tượng PostResponse
def get_post(post_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {post_id} not found."
        )
    return post

## StarletteHTTPException Handler
@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again."
    )

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail": message},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code,
            "title": exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )


### RequestValidationError Handler
@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": exception.errors()},
        )
    
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
