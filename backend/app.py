from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .api.youtube import router as youtube_router
from .api.denoise import router as denoise_router
from .api.silence import router as silence_router
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI(title="AI Voice Studio")

from fastapi.staticfiles import StaticFiles

app.mount(
    "/history",
    StaticFiles(directory=os.path.join(BASE_DIR, "history")),
    name="history"
)


# -------------------- CORS --------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Static Files --------------------

app.mount(
    "/history",
    StaticFiles(directory=os.path.join(BASE_DIR, "history")),
    name="history"
)

app.mount(
    "/static",
    StaticFiles(directory=os.path.join(BASE_DIR, "../frontend/static")),
    name="static"
)

app.mount(
    "/storage",
    StaticFiles(directory=os.path.join(BASE_DIR, "storage")),
    name="storage"
)

# Simple server-side sessions (demo). Change secret in production.
app.add_middleware(SessionMiddleware, secret_key="change-me-to-a-random-secret")


# -------------------- Templates --------------------
templates = Jinja2Templates(
    directory=os.path.join(BASE_DIR, "../frontend/templates")
)

# -------------------- Routers --------------------
app.include_router(youtube_router)
app.include_router(denoise_router)
app.include_router(silence_router)   # ✅ NEW FEATURE ADDED

# -------------------- Pages --------------------

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/youtube")
async def youtube(request: Request):
    return templates.TemplateResponse("youtube.html", {"request": request})


@app.get("/denoise")
async def denoise(request: Request):
    return templates.TemplateResponse("denoise.html", {"request": request})


@app.get("/silence")
async def silence(request: Request):
    return templates.TemplateResponse("silence.html", {"request": request})


@app.get("/login")
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
async def login_post(request: Request):
    form = await request.form()
    username = (form.get("username") or "").strip()
    password = (form.get("password") or "").strip()

    # Demo credential check (case-insensitive)
    if username.lower() == "appu" and password.lower() == "appu@123":
        request.session["user"] = username
        return RedirectResponse(url="/ai_studio")

    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid username or password"})


@app.get("/ai_studio")
async def ai_studio(request: Request):
    # Require login
    user = request.session.get("user")
    if not user:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse("ai_studio.html", {"request": request, "user": user})
