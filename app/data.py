from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_FILE = DATA_DIR / "site_data.json"

DEFAULT_SITE_DATA: dict[str, Any] = {
    "brand": {
        "name": "Dharynails Studios",
        "tagline": "Manicure, pedicure, polygel y cursos profesionales en Talca",
        "whatsapp": "569XXXXXXXX",
        "instagram": "dharynails_studios",
        "instagram_url": "https://www.instagram.com/dharynails_studios/",
        "city": "Talca · Valles del Country",
        "address": "16 Nte. 3813, 3460000 Talca, Maule",
        "maps_url": "https://www.google.com/maps/search/?api=1&query=16%20Nte.%203813%2C%203460000%20Talca%2C%20Maule",
        "hours": "Lunes a sábado, 10:00 a 19:00 hrs",
        "followers": "+17.4k",
        "google_rating": "4.9",
        "google_reviews": "29",
    },
    "texts": {
        "hero_title": "Reserva tu manicure, pedicure o curso en Talca",
        "hero_lead": "Agenda fácil por WhatsApp, revisa precios, elige tu servicio y recibe atención profesional en Dharynails Studios.",
        "diagnosis": "Una vitrina premium que ordena servicios, productos, cursos y seguimiento de clientas para convertir más consultas en reservas reales.",
    },
    "services": [
        {"id": "manicure-rusa", "name": "Manicure Rusa", "price": 27000, "price_label": "desde $27.000", "duration": "90 min", "active": True, "description": "Limpieza profunda de cutícula, preparación prolija y acabado elegante para manos impecables.", "badge": "Más solicitada", "image": "https://images.pexels.com/photos/3997379/pexels-photo-3997379.jpeg?auto=compress&cs=tinysrgb&w=900"},
        {"id": "manicure-permanente", "name": "Manicure Permanente", "price": 22000, "price_label": "desde $22.000", "duration": "75 min", "active": True, "description": "Color duradero, brillo de salón y terminación limpia para clientas que quieren verse listas toda la semana.", "badge": "Agenda rápida", "image": "https://images.unsplash.com/photo-1604654894610-df63bc536371?auto=format&fit=crop&w=900&q=80"},
        {"id": "kapping-refuerzo", "name": "Kapping / Refuerzo", "price": 30000, "price_label": "desde $30.000", "duration": "100 min", "active": True, "description": "Refuerzo para uñas naturales con estructura, resistencia y acabado delicado.", "badge": "Fortalece", "image": "https://images.pexels.com/photos/3997386/pexels-photo-3997386.jpeg?auto=compress&cs=tinysrgb&w=900"},
        {"id": "unas-extension", "name": "Uñas con extensión", "price": 38000, "price_label": "desde $38.000", "duration": "120 min", "active": True, "description": "Largo, forma y diseño a elección para un resultado llamativo, femenino y personalizado.", "badge": "Premium", "image": "https://images.pexels.com/photos/704815/pexels-photo-704815.jpeg?auto=compress&cs=tinysrgb&w=900"},
        {"id": "pedicure", "name": "Pedicure", "price": 27000, "price_label": "desde $27.000", "duration": "80 min", "active": True, "description": "Cuidado de pies, limpieza, color y terminación suave para una experiencia completa.", "badge": "Cuidado total", "image": "https://images.pexels.com/photos/3997989/pexels-photo-3997989.jpeg?auto=compress&cs=tinysrgb&w=900"},
    ],
    "courses": [
        {"id": "curso-manicure-permanente", "name": "Curso Manicure Permanente", "price": 0, "price_label": "Consultar", "active": True, "description": "Aprende preparación, esmaltado permanente, bioseguridad y atención profesional.", "spots": "Cupos limitados"},
        {"id": "curso-polygel", "name": "Curso Polygel", "price": 0, "price_label": "Consultar", "active": True, "description": "Técnica profesional de extensión, estructura y acabado de salón.", "spots": "Certificación"},
        {"id": "curso-tecnica-hibrida", "name": "Curso Técnica Híbrida", "price": 0, "price_label": "Consultar", "active": True, "description": "Combinación de técnicas para resultados resistentes y comerciales.", "spots": "Nivel pro"},
    ],
    "products": [
        {"id": "aceite-cuticula", "name": "Aceite de cutícula", "price": 5990, "price_label": "$5.990", "stock": 12, "active": True, "description": "Hidrata cutículas y ayuda a mantener la manicure por más tiempo."},
        {"id": "crema-manos", "name": "Crema hidratante de manos", "price": 6990, "price_label": "$6.990", "stock": 10, "active": True, "description": "Manos suaves después del servicio o para rutina diaria."},
        {"id": "lima-profesional", "name": "Lima profesional", "price": 2990, "price_label": "$2.990", "stock": 20, "active": True, "description": "Lima práctica para retoques suaves en casa."},
        {"id": "kit-post-manicure", "name": "Kit cuidado post manicure", "price": 12990, "price_label": "$12.990", "stock": 8, "active": True, "description": "Kit recomendado para cuidar brillo, cutícula y duración."},
        {"id": "esmalte-nude", "name": "Esmalte tono nude", "price": 7990, "price_label": "$7.990", "stock": 7, "active": True, "description": "Tono elegante para retoques y cuidado personal."},
        {"id": "removedor-suave", "name": "Removedor suave", "price": 4990, "price_label": "$4.990", "stock": 9, "active": True, "description": "Fórmula suave para retirar producto sin maltratar."},
    ],
    "gallery": [
        {"title": "Manicure rusa limpia", "service": "Cutícula prolija + esmaltado natural", "image": "https://images.pexels.com/photos/3997379/pexels-photo-3997379.jpeg?auto=compress&cs=tinysrgb&w=900", "tag": "Antes/después"},
        {"title": "Permanente rosado premium", "service": "Color duradero con brillo de salón", "image": "https://images.pexels.com/photos/3997386/pexels-photo-3997386.jpeg?auto=compress&cs=tinysrgb&w=900", "tag": "Más pedido"},
        {"title": "Kapping / Refuerzo", "service": "Estructura natural para uñas firmes", "image": "https://images.unsplash.com/photo-1604654894610-df63bc536371?auto=format&fit=crop&w=900&q=80", "tag": "Refuerzo"},
        {"title": "Nail art delicado", "service": "Diseño femenino para eventos y fotos", "image": "https://images.pexels.com/photos/704815/pexels-photo-704815.jpeg?auto=compress&cs=tinysrgb&w=900", "tag": "Diseño"},
    ],
    "benefits_client": ["Ve precios, horarios y ubicación antes de escribir.", "Reserva con un mensaje claro y ordenado por WhatsApp.", "Elige diseño, productos y curso sin perder tiempo."],
    "benefits_artist": ["Menos preguntas repetidas por WhatsApp.", "Más ticket promedio con productos y cursos.", "Seguimiento de clientas desde admin local."],
    "testimonials": [
        {"name": "Clienta Google", "text": "Atención profesional, detalles prolijos y muy buen resultado."},
        {"name": "Clienta Talca", "text": "Me gusta poder ver precios, horario y pedir hora rápido por WhatsApp."},
        {"name": "Alumna", "text": "Los cursos se ven claros y dan confianza para consultar cupos."},
    ],
    "reservations": [],
    "clients": [],
}

LIST_KEYS = {"services", "courses", "products", "gallery", "benefits_client", "benefits_artist", "testimonials", "reservations", "clients"}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        elif key in LIST_KEYS and isinstance(value, list):
            result[key] = value
        else:
            result[key] = value
    return result


def load_site_data() -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        save_site_data(DEFAULT_SITE_DATA)
        return copy.deepcopy(DEFAULT_SITE_DATA)
    try:
        stored = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(stored, dict):
            raise ValueError("site_data.json debe contener un objeto JSON")
        return _deep_merge(DEFAULT_SITE_DATA, stored)
    except Exception:
        return copy.deepcopy(DEFAULT_SITE_DATA)


def save_site_data(payload: dict[str, Any]) -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    merged = _deep_merge(DEFAULT_SITE_DATA, payload)
    DATA_FILE.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    return merged


def active_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [item for item in items if item.get("active", True)]


def catalog_from(data: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    gallery = data.get("gallery") or DEFAULT_SITE_DATA["gallery"]
    for service in active_items(data.get("services", [])):
        item = dict(service)
        item["type"] = "Servicio"
        items.append(item)
    for course in active_items(data.get("courses", [])):
        item = dict(course)
        item["type"] = "Curso"
        item.setdefault("image", gallery[1]["image"])
        item.setdefault("duration", "Clase práctica")
        item.setdefault("badge", "Curso")
        items.append(item)
    for product in active_items(data.get("products", [])):
        item = dict(product)
        item["type"] = "Producto"
        item.setdefault("image", gallery[2]["image"])
        item.setdefault("duration", "Retiro/consulta")
        item.setdefault("badge", "Producto")
        items.append(item)
    return items


def get_site_data() -> dict[str, Any]:
    return load_site_data()


def catalog() -> list[dict[str, Any]]:
    return catalog_from(load_site_data())
