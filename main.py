from datetime import datetime
from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

DEMO_USER = "admin"
DEMO_PASS = "admin"
COOKIE_NAME = "session_user"


def ctx(request: Request, **extra):
    return {
        "request": request,
        "year": datetime.now().year,
        **extra,
    }


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", ctx(request))


# -------- CONTACT --------
@app.get("/contact")
def contact_get(request: Request):
    return templates.TemplateResponse("contact.html", ctx(request, ok=False))


@app.post("/contact")
def contact_post(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...),
):
    print("CONTACT:", name, email, message)
    return templates.TemplateResponse("contact.html", ctx(request, ok=True))


# -------- LOGIN --------
@app.get("/login")
def login_get(request: Request):
    return templates.TemplateResponse("login.html", ctx(request, error=""))


@app.post("/login")
def login_post(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    if username == DEMO_USER and password == DEMO_PASS:
        resp = RedirectResponse(url="/dashboard", status_code=303)
        resp.set_cookie(COOKIE_NAME, username, httponly=True)
        return resp

    return templates.TemplateResponse(
        "login.html",
        ctx(request, error="Onjuiste inloggegevens"),
        status_code=401,
    )


# -------- DASHBOARD --------
@app.get("/dashboard")
def dashboard(request: Request):
    user = request.cookies.get(COOKIE_NAME)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse("dashboard.html", ctx(request, user=user))


@app.post("/logout")
def logout():
    resp = RedirectResponse(url="/", status_code=303)
    resp.delete_cookie(COOKIE_NAME)
    return resp
