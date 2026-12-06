from fastapi import FastAPI, Request, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from schemas import PostCreate, PostResponse

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static") # thư mục static chứa các file tĩnh như CSS, JS, hình ảnh

templates = Jinja2Templates(directory="templates") # thư mục templates chứa các file HTML

posts: list[dict] = [
    {
        "id": 1,
        "author": "John Doe",
        "title": "FastAPI is Awesome",
        "content": "This framework is really easy to use and powerful.",
        "published": True,
        "date_posted": "2024-06-01"
    },
    {
        "id": 2,
        "author": "Jane Smith",
        "title": "Python Tips and Tricks",
        "content": "Here are some useful Python tips and tricks.",
        "published": False,
        "date_posted": "2026-11-21"
    }
]


@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
def home(request: Request):
  return templates.TemplateResponse(request, "home.html", {"posts": posts, "title": "Home"},)

@app.get("/posts/{post_id}", include_in_schema=False)
def post_page(request: Request, post_id: int):
    for post in posts:
       title = post["title"][:20]
       if post["id"] == post_id:
          return templates.TemplateResponse(
            request,
            "post.html",
            {"post": post, "title": title},
          )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {post_id} not found")


# response_model đóng vai trò như một biện pháp bảo vệ, giúp đảm bảo rằng dữ liệu trả về từ API sẽ tuân thủ theo cấu trúc và kiểu dữ liệu đã được định nghĩa trong schema. Nếu dữ liệu trả về không khớp với schema, FastAPI sẽ tự động trả về lỗi 500 Internal Server Error, giúp phát hiện sớm các vấn đề trong quá trình phát triển và bảo trì ứng dụng.
@app.get("/api/posts", response_model=list[PostResponse]) # response_model=list[PostResponse] chỉ định kiểu dữ liệu trả về là một danh sách các đối tượng PostResponse
def get_posts():
    return posts


## Create Post
@app.post(
    "/api/posts",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(post: PostCreate):
    new_id = max(p["id"] for p in posts) + 1 if posts else 1
    new_post = {
        "id": new_id,
        "author": post.author,
        "title": post.title,
        "content": post.content,
        "date_posted": "April 23, 2025",
    }
    posts.append(new_post)
    return new_post


@app.get("/api/posts/{post_id}", response_model=PostResponse) # response_model=PostResponse chỉ định kiểu dữ liệu trả về là một đối tượng PostResponse
def get_post(post_id: int):
    for post in posts:
       if post["id"] == post_id:
          return {"data": post}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {post_id} not found")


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
