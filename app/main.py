from __future__ import annotations

import hashlib
import hmac
import os
import time
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, quote
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.data import DATA_FILE, active_items, catalog_from, get_site_data, save_site_data

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"

app = FastAPI(title="Dharynails Studios", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

ADMIN_COOKIE = "fabrick_admin_session"
ADMIN_SESSION_TTL = 60 * 60 * 8
ADMIN_PASSWORD_ENV = "ADMIN_PASSWORD"
ADMIN_SECRET_ENV = "ADMIN_SECRET"
ADMIN_DEFAULT_PASSWORD = "fabrick-admin"


def admin_password() -> str:
    return os.getenv(ADMIN_PASSWORD_ENV, ADMIN_DEFAULT_PASSWORD)


def admin_secret() -> str:
    seed = os.getenv(ADMIN_SECRET_ENV) or f"{ROOT}:{admin_password()}"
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


def wants_json(request: Request) -> bool:
    return request.url.path.startswith("/api/") or "application/json" in request.headers.get("accept", "")


def is_public_host(request: Request) -> bool:
    host = request.headers.get("host", "").split(":", 1)[0].lower()
    return host not in {"127.0.0.1", "localhost", "0.0.0.0", ""}


@app.middleware("http")
async def admin_security_middleware(request: Request, call_next):
    path = request.url.path
    protected = (
        path in {"/admin", "/admin.html", "/login.html", "/api/clients"}
        or path.startswith("/admin/")
        or path.startswith("/api/admin")
        or (path == "/api/bookings" and request.method == "GET")
    )
    if protected and is_public_host(request):
        return JSONResponse({"ok": False, "message": "Admin privado bloqueado en enlace público"}, status_code=403)
    if protected and not is_valid_admin_session(request.cookies.get(ADMIN_COOKIE)):
        if wants_json(request):
            return JSONResponse({"ok": False, "message": "Login admin requerido"}, status_code=401)
        return RedirectResponse(f"/login.html?next={path}", status_code=303)
    response = await call_next(request)
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    if protected or path == "/login.html":
        response.headers["Cache-Control"] = "no-store"
    return response


class Reservation(BaseModel):
    name: str = Field(min_length=2)
    phone: str = Field(default="", min_length=0)
    whatsapp: str = Field(default="", min_length=0)
    service: str = Field(min_length=2)
    date: str = Field(default="Por confirmar")
    time: str = Field(default="Por confirmar")
    notes: str = Field(default="")
    cart: list[dict[str, Any]] = Field(default_factory=list)


class SitePayload(BaseModel):
    brand: dict[str, Any]
    texts: dict[str, Any]
    services: list[dict[str, Any]]
    courses: list[dict[str, Any]] = Field(default_factory=list)
    products: list[dict[str, Any]] = Field(default_factory=list)
    gallery: list[dict[str, Any]] = Field(default_factory=list)
    benefits_client: list[str] = Field(default_factory=list)
    benefits_artist: list[str] = Field(default_factory=list)
    testimonials: list[dict[str, Any]] = Field(default_factory=list)
    reservations: list[dict[str, Any]] = Field(default_factory=list)
    clients: list[dict[str, Any]] = Field(default_factory=list)


class StatusPayload(BaseModel):
    status: str


def whatsapp_number(data: dict[str, Any]) -> str:
    raw = str((data.get("brand") or {}).get("whatsapp") or "")
    if "X" in raw.upper():
        return ""
    digits = "".join(ch for ch in raw if ch.isdigit())
    return digits if len(digits) >= 8 else ""


def whatsapp_chat_url(data: dict[str, Any], message: str = "") -> str:
    number = whatsapp_number(data)
    base = f"https://wa.me/{number}" if number else "https://wa.me/"
    return f"{base}?text={quote(message)}" if message else base


def template_context() -> dict[str, Any]:
    data = get_site_data()
    services = active_items(data["services"])
    products = active_items(data["products"])
    courses = active_items(data["courses"])
    return {
        "brand": data["brand"],
        "texts": data["texts"],
        "services": services,
        "courses": courses,
        "products": products,
        "gallery": data["gallery"],
        "benefits_client": data["benefits_client"],
        "benefits_artist": data["benefits_artist"],
        "testimonials": data["testimonials"],
        "reservations": data.get("reservations", []),
        "clients": data.get("clients", []),
        "catalog": catalog_from(data),
        "data_file": str(DATA_FILE),
        "whatsapp_number": whatsapp_number(data),
        "whatsapp_base": whatsapp_chat_url(data),
        "whatsapp_ready": bool(whatsapp_number(data)),
    }


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", template_context() | {"initial_section": ""})


PAGE_META = {
    "servicios": ("Servicios y precios", "Manicure, pedicure, polygel y cuidado de uñas con precios claros.", "Servicios", "Elige un servicio con precio visible y agenda rápido por WhatsApp."),
    "agenda": ("Agenda tu hora", "Reserva manicure o pedicure con fecha, hora y mensaje listo para WhatsApp.", "Agenda", "Reserva sin recorrer toda la web: servicio, fecha, hora y tus datos en una sola pantalla."),
    "productos": ("Productos para uñas", "Productos de cuidado de uñas con carrito liviano y pedido por WhatsApp.", "Productos", "Agrega productos al carrito superior y envía el pedido por WhatsApp."),
    "cursos": ("Cursos de uñas", "Cursos y certificaciones de manicure/pedicure con consulta directa.", "Cursos", "Revisa cursos disponibles y consulta cupos directamente."),
    "contacto": ("Contacto", "WhatsApp, Instagram, ubicación, horario y reputación de Dharynails Studios.", "Contacto", "Todos los canales importantes en una página limpia."),
}


def page_context(page_id: str) -> dict[str, Any]:
    title, description, kicker, lead = PAGE_META[page_id]
    return template_context() | {"page_id": page_id, "page_title": title, "page_description": description, "page_kicker": kicker, "page_lead": lead}


@app.get("/servicios")
def servicios_page(request: Request):
    return templates.TemplateResponse(request, "page.html", page_context("servicios"))


@app.get("/agenda")
def agenda_page(request: Request):
    return templates.TemplateResponse(request, "page.html", page_context("agenda"))


@app.get("/productos")
def productos_page(request: Request):
    return templates.TemplateResponse(request, "page.html", page_context("productos"))


@app.get("/cursos")
def cursos_page(request: Request):
    return templates.TemplateResponse(request, "page.html", page_context("cursos"))


@app.get("/contacto")
def contacto_page(request: Request):
    return templates.TemplateResponse(request, "page.html", page_context("contacto"))


@app.get("/login.html")
def login_page(request: Request, next: str = "/admin.html"):
    safe_next = next if next.startswith("/") and not next.startswith("//") else "/admin.html"
    return templates.TemplateResponse(
        request,
        "login.html",
        template_context() | {"next_url": safe_next, "auth_error": "", "default_password_enabled": admin_password() == ADMIN_DEFAULT_PASSWORD},
    )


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
        response.set_cookie(ADMIN_COOKIE, sign_admin_session(expires_at), max_age=ADMIN_SESSION_TTL, httponly=True, samesite="strict", secure=request.url.scheme == "https")
        return response
    return templates.TemplateResponse(
        request,
        "login.html",
        template_context() | {"next_url": next_url, "auth_error": "Clave incorrecta. Revisa ADMIN_PASSWORD o usa la clave local definida.", "default_password_enabled": admin_password() == ADMIN_DEFAULT_PASSWORD},
        status_code=401,
    )


@app.post("/logout")
def logout():
    response = RedirectResponse("/login.html", status_code=303)
    response.delete_cookie(ADMIN_COOKIE)
    return response


def admin_context(section: str = "dashboard") -> dict[str, Any]:
    data = get_site_data()
    reservations = data.get("reservations", [])
    clients = data.get("clients", [])
    stats = {
        "servicios": len(data["services"]),
        "cursos": len(data["courses"]),
        "productos": len(data["products"]),
        "reservas": len(reservations),
        "clientas": len(clients),
        "nuevas": sum(1 for r in reservations if r.get("status") == "nueva"),
    }
    return template_context() | {"stats": stats, "admin_section": section}


@app.get("/admin")
@app.get("/admin.html")
def admin(request: Request):
    return templates.TemplateResponse(request, "admin.html", admin_context())


@app.get("/admin/servicios")
def admin_servicios(request: Request):
    return templates.TemplateResponse(request, "admin.html", admin_context("servicios"))


@app.get("/admin/productos")
def admin_productos(request: Request):
    return templates.TemplateResponse(request, "admin.html", admin_context("productos"))


@app.get("/admin/reservas")
def admin_reservas(request: Request):
    return templates.TemplateResponse(request, "admin.html", admin_context("reservas"))


@app.get("/admin/clientas")
def admin_clientas(request: Request):
    return templates.TemplateResponse(request, "admin.html", admin_context("clientas"))


def money(value: Any) -> str:
    try:
        return f"${int(value):,}".replace(",", ".")
    except Exception:
        return "$0"


def services_html(items: list[dict[str, Any]]) -> str:
    data = get_site_data()
    cards = []
    for item in items:
        name = escape(str(item.get("name", "")))
        description = escape(str(item.get("description", "")))
        image = escape(str(item.get("image", "")))
        badge = escape(str(item.get("badge", "Servicio")))
        price_label = escape(str(item.get("price_label") or money(item.get("price", 0))))
        duration = escape(str(item.get("duration", "")))
        wa = whatsapp_chat_url(data, f"Hola Dharynails, quiero consultar por {item.get('name', '')}.")
        cards.append(f'''<article class="service-card reveal is-visible"><div class="service-card__image"><img src="{image}" alt="{name}" loading="lazy"></div><div class="service-card__body"><span class="pill">{badge}</span><h3>{name}</h3><p>{description}</p><div class="price-line"><strong>{price_label}</strong><small>{duration}</small></div><div class="card-actions"><a class="btn btn-small" href="/agenda" data-service-jump="{name}">Reservar este servicio</a><a class="btn btn-mini-wa" href="{wa}" target="_blank" rel="noopener">Consultar por WhatsApp</a></div></div></article>''')
    return "".join(cards)


def products_html(items: list[dict[str, Any]]) -> str:
    cards = []
    for item in items:
        item_id = escape(str(item.get("id", "")))
        name = escape(str(item.get("name", "")))
        description = escape(str(item.get("description", "")))
        price_label = escape(str(item.get("price_label") or money(item.get("price", 0))))
        stock = escape(str(item.get("stock", "consultar")))
        price = int(item.get("price", 0) or 0)
        cards.append(f'''<article class="product-card reveal is-visible"><h3>{name}</h3><p>{description}</p><strong>{price_label}</strong><small>Stock: {stock}</small><button class="btn btn-small add-btn" data-id="{item_id}" data-name="{name}" data-price="{price}" data-price-label="{price_label}">Agregar</button></article>''')
    return "".join(cards)


def booking_summary_html(record: dict[str, Any], whatsapp_url: str = "") -> str:
    service = escape(str(record.get("service", "")))
    date = escape(str(record.get("date", "")))
    time_label = escape(str(record.get("time", "")))
    name = escape(str(record.get("name", "")))
    phone = escape(str(record.get("phone", "")))
    safe_whatsapp_url = escape(str(whatsapp_url), quote=True)
    link = f'<a class="whatsapp-link is-ready" href="{safe_whatsapp_url}" target="_blank" rel="noopener">Abrir WhatsApp</a>' if safe_whatsapp_url else ""
    return f'''<div class="booking-summary-card"><strong>Reserva guardada</strong><span>{service} · {date} · {time_label}</span><small>{name} · {phone}</small>{link}</div>'''


@app.get("/api/health")
def health():
    return {"ok": True, "app": "Dharynails Studios", "host": "127.0.0.1", "port": 8000, "storage": "json-local", "data_file": str(DATA_FILE)}


@app.get("/manifest.json")
def manifest_json():
    return FileResponse(STATIC_DIR / "manifest.json", media_type="application/manifest+json")


@app.get("/service-worker.js")
def service_worker_js():
    return FileResponse(STATIC_DIR / "service-worker.js", media_type="application/javascript")


@app.get("/api/catalogo")
def api_catalogo():
    data = get_site_data()
    return {"brand": data["brand"], "items": catalog_from(data)}


@app.get("/api/business")
def api_business(request: Request):
    data = get_site_data()
    if request.headers.get("HX-Request"):
        brand = data["brand"]
        return HTMLResponse(f'''<div class="booking-summary-card muted-card"><strong>{brand.get('name')}</strong><span>{brand.get('hours')}</span><small>{brand.get('address')}</small></div>''')
    return {"ok": True, "business": data["brand"], "texts": data["texts"]}


@app.get("/api/servicios")
@app.get("/api/services")
def api_servicios(request: Request, q: str = ""):
    items = active_items(get_site_data()["services"])
    if q:
        query = q.lower().strip()
        items = [item for item in items if query in item.get("name", "").lower() or query in item.get("description", "").lower()]
    if request.headers.get("HX-Request"):
        return HTMLResponse(services_html(items))
    return {"ok": True, "items": items}


@app.get("/api/products")
def api_products(request: Request, q: str = ""):
    items = active_items(get_site_data()["products"])
    if q:
        query = q.lower().strip()
        items = [item for item in items if query in item.get("name", "").lower() or query in item.get("description", "").lower()]
    if request.headers.get("HX-Request"):
        return HTMLResponse(products_html(items))
    return {"ok": True, "items": items}


@app.get("/api/bookings")
def api_bookings():
    return {"ok": True, "items": get_site_data().get("reservations", [])}


@app.get("/api/clients")
def api_clients():
    return {"ok": True, "items": get_site_data().get("clients", [])}


@app.get("/api/admin/config")
def api_admin_config():
    return get_site_data()


@app.post("/api/admin/config")
def api_admin_save(payload: SitePayload):
    data = save_site_data(payload.model_dump())
    return {"ok": True, "message": "Cambios guardados en JSON local", "data_file": str(DATA_FILE), "data": data}


@app.get("/api/admin/reservas")
def api_admin_reservas():
    return {"ok": True, "items": get_site_data().get("reservations", [])}


@app.patch("/api/admin/reservas/{reservation_id}")
def api_admin_update_reserva(reservation_id: str, payload: StatusPayload):
    data = get_site_data()
    updated = False
    for item in data.setdefault("reservations", []):
        if str(item.get("id")) == reservation_id:
            item["status"] = payload.status
            updated = True
            break
    if updated:
        save_site_data(data)
    return {"ok": updated, "data_file": str(DATA_FILE)}


@app.post("/api/bookings")
async def create_booking_htmx(request: Request):
    form = await request.form()
    reservation = Reservation(
        name=str(form.get("name") or ""),
        phone=str(form.get("phone") or form.get("whatsapp") or ""),
        service=str(form.get("service") or ""),
        date=str(form.get("date") or "Por confirmar"),
        time=str(form.get("time") or "Por confirmar"),
        notes=str(form.get("notes") or ""),
        cart=[],
    )
    result = save_reservation_record(reservation)
    if request.headers.get("HX-Request"):
        return HTMLResponse(booking_summary_html(result["record"], result["whatsapp_url"]))
    return {k: v for k, v in result.items() if k != "record"}


@app.post("/api/reservas")
def create_reservation(reservation: Reservation):
    result = save_reservation_record(reservation)
    return {k: v for k, v in result.items() if k != "record"}


def save_reservation_record(reservation: Reservation) -> dict[str, Any]:
    data = get_site_data()
    total = sum(int(item.get("price", 0)) * int(item.get("qty", 1)) for item in reservation.cart if isinstance(item, dict))
    phone = reservation.phone or reservation.whatsapp
    rid = f"res-{int(time.time() * 1000)}"
    record = {
        "id": rid,
        "status": "nueva",
        "created_at": int(time.time()),
        "service": reservation.service,
        "date": reservation.date,
        "time": reservation.time,
        "name": reservation.name,
        "phone": phone,
        "comment": reservation.notes,
        "cart": reservation.cart,
        "total": total,
    }
    data.setdefault("reservations", []).insert(0, record)
    upsert_client(data, record)
    save_site_data(data)
    message = build_whatsapp_message(reservation, total, data)
    return {"ok": True, "mode": "json-local", "record": record, "reservation_id": rid, "message": "Reserva guardada y WhatsApp preparado.", "whatsapp_url": whatsapp_chat_url(data, message), "total": total}


def upsert_client(data: dict[str, Any], record: dict[str, Any]) -> None:
    clients = data.setdefault("clients", [])
    phone = str(record.get("phone") or "").strip()
    found = next((c for c in clients if phone and str(c.get("phone")) == phone), None)
    payload = {
        "name": record.get("name"),
        "phone": phone,
        "last_service": record.get("service"),
        "last_date": record.get("date"),
        "next_suggested": "En 3 a 4 semanas",
        "status": "frecuente" if found else "nueva",
    }
    if found:
        found.update(payload)
    else:
        clients.insert(0, payload)


def build_whatsapp_message(reservation: Reservation, total: int, data: dict[str, Any]) -> str:
    phone = reservation.phone or reservation.whatsapp
    lines = [
        "Hola Dharynails, quiero reservar:",
        f"Servicio: {reservation.service}",
        f"Fecha: {reservation.date or 'Por confirmar'}",
        f"Hora: {reservation.time or 'Por confirmar'}",
        f"Nombre: {reservation.name}",
        f"Teléfono: {phone}",
        f"Comentario: {reservation.notes or 'Sin comentario'}",
        "Vengo desde la web.",
    ]
    if reservation.cart:
        lines.append("\nProductos/extra seleccionados:")
        for item in reservation.cart:
            lines.append(f"- {item.get('name')} x {item.get('qty', 1)}")
        lines.append(f"Total estimado: ${total:,.0f}".replace(",", "."))
    return "\n".join(lines)
