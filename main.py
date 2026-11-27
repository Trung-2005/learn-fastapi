from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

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


@app.get("/api/posts")
def get_posts():
    return {"data": posts}

