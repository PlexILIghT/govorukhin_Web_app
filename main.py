from fastapi import FastAPI, Request, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import sqlite3

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
templates = Jinja2Templates(directory="templates")
DB_PATH = "app.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def startup():
    conn = get_db()
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, password TEXT)")
    conn.commit()
    conn.close()

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    # Исправлено: новая сигнатура TemplateResponse
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )

@app.post("/register")
async def register_user(username: str = Form(...), password: str = Form(...)):
    conn = get_db()
    conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/login", status_code=303)

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )

@app.post("/login")
async def login_user(response: Response, username: str = Form(...), password: str = Form(...)):
    conn = get_db()
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    try:
        cursor = conn.execute(query)
        user = cursor.fetchone()
    except Exception as e:
        conn.close()
        return HTMLResponse(content=f"Ошибка БД: {e}", status_code=400)

    conn.close()
    if user:
        redirect = RedirectResponse(url="/greeting", status_code=303)
        redirect.set_cookie(key="session_user", value=user["username"])
        return redirect
    return HTMLResponse(content="Неверный логин или пароль", status_code=401)

@app.get("/greeting", response_class=HTMLResponse)
async def greeting_page(request: Request):
    session_user = request.cookies.get("session_user")
    if not session_user:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="greeting.html",
        context={"username": session_user}
    )