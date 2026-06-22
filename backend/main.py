from pathlib import Path
import hashlib
import hmac
import os
import sys
import time
from urllib.parse import parse_qs

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from routes.productos import router as productos_router
from routes.usuarios import router as usuarios_router
from routes.ordenes import router as ordenes_router
from services.localdb import health as localdb_health
from services.pocketbase import admin_resumen, pocketbase_health

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
ADMIN_COOKIE = "fabrick_admin_session"
ADMIN_SESSION_TTL = 60 * 60 * 8
ADMIN_DEFAULT_PASSWORD = "fabrick-admin"


def admin_password() -> str:
    return os.getenv("ADMIN_PASSWORD", ADMIN_DEFAULT_PASSWORD)


def admin_secret() -> str:
    seed = os.getenv("ADMIN_SECRET") or f"{ROOT}:{admin_password()}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()


def sign_admin_session(expires_at: int) -> str:
    payload = f"admin:{expires_at}"
    signature = hmac.new(admin_secret().encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}:{signature}"


def is_valid_admin_session(token: str | None) -> bool:
    if not token:
        return False
    try:
        user, expires, signature = token.split(":", 2)
        expires_at = int(expires)
    except ValueError:
        return False
    if user != "admin" or expires_at < int(time.time()):
        return False
    expected = hmac.new(admin_secret().encode("utf-8"), f"{user}:{expires_at}".encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature, expected)


app = FastAPI(title="Aura Nails Studio", version="0.3.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def protect_admin(request: Request, call_next):
    host = request.headers.get("host", "")
    path = request.url.path
    public_tunnel = "serveousercontent.com" in host or "localhost.run" in host or "trycloudflare.com" in host
    protected = path == "/admin.html" or path.startswith("/api/admin")
    if public_tunnel and protected:
        return PlainTextResponse("Admin privado bloqueado en el enlace público temporal.", status_code=403)
    if protected and not is_valid_admin_session(request.cookies.get(ADMIN_COOKIE)):
        if path.startswith("/api/") or "application/json" in request.headers.get("accept", ""):
            return JSONResponse({"ok": False, "message": "Login admin requerido"}, status_code=401)
        return RedirectResponse(f"/login.html?next={path}", status_code=303)
    response = await call_next(request)
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    if path.endswith((".html", ".css", ".js")) or path == "/" or protected:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


app.include_router(productos_router, prefix="/api/productos", tags=["productos"])
app.include_router(usuarios_router, prefix="/api/usuarios", tags=["usuarios"])
app.include_router(ordenes_router, prefix="/api/ordenes", tags=["ordenes"])
app.mount("/css", StaticFiles(directory=FRONTEND / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND / "js"), name="js")


@app.get("/api/health")
def health():
    return {"ok": True, "app": "Aura Nails Studio", "pocketbase": pocketbase_health(), "sqlite": localdb_health()}


@app.get("/api/admin/resumen")
def resumen_admin():
    return admin_resumen()


@app.post("/login.html")
async def login_submit(request: Request):
    body = (await request.body()).decode("utf-8")
    form = {key: values[-1] for key, values in parse_qs(body, keep_blank_values=True).items()}
    next_url = form.get("next", "/admin.html")
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url = "/admin.html"
    if hmac.compare_digest(form.get("password", ""), admin_password()):
        expires_at = int(time.time()) + ADMIN_SESSION_TTL
        response = RedirectResponse(next_url, status_code=303)
        response.set_cookie(
            ADMIN_COOKIE,
            sign_admin_session(expires_at),
            max_age=ADMIN_SESSION_TTL,
            httponly=True,
            samesite="strict",
            secure=request.url.scheme == "https",
        )
        return response
    return RedirectResponse("/login.html?error=1", status_code=303)


@app.post("/logout")
def logout():
    response = RedirectResponse("/login.html", status_code=303)
    response.delete_cookie(ADMIN_COOKIE)
    return response


@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


@app.get("/{page_name}")
def page(page_name: str):
    allowed = {"index.html", "servicios.html", "productos.html", "carrito.html", "contacto.html", "admin.html", "login.html"}
    return FileResponse(FRONTEND / (page_name if page_name in allowed else "index.html"))
