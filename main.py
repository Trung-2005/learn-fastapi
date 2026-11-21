from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()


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


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
@app.get("/posts", response_class=HTMLResponse, include_in_schema=False)
def home():
  return f"<h1>{posts[0]['title']}</h1>"


@app.get("/api/posts")
def get_posts():
    return {"data": posts}

