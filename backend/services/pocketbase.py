import os
from typing import Any
import requests
from services.localdb import list_orders

PB_URL = os.getenv("PB_URL", "http://127.0.0.1:8090").rstrip("/")

DEMO_PRODUCTOS = [{'id': 'manicure-rusa-aura',
  'nombre': 'Manicure Rusa Aura',
  'slug': 'manicure-rusa-aura',
  'categoria': 'Servicios',
  'descripcion': 'Preparación profunda de cutícula, nivelación suave y esmaltado perfecto para una '
                 'terminación limpia de studio.',
  'precio': 18990,
  'stock': 16,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/3997379/pexels-photo-3997379.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Top',
  'tono': 'Base nude / color a elección',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'esmaltado-permanente-gloss',
  'nombre': 'Esmaltado Permanente Gloss',
  'slug': 'esmaltado-permanente-gloss',
  'categoria': 'Servicios',
  'descripcion': 'Color intenso, brillo gel y sellado de larga duración. Ideal para clientas que quieren '
                 'agenda rápida y resultado prolijo.',
  'precio': 15990,
  'stock': 20,
  'activo': True,
  'imagen': 'https://images.unsplash.com/photo-1604654894610-df63bc536371?auto=format&fit=crop&w=900&q=80',
  'badge': 'Agenda',
  'tono': 'Gloss rosado',
  'image_credit': 'Unsplash · imagen referencial libre'},
 {'id': 'nail-art-minimal-aura',
  'nombre': 'Nail Art Minimal Aura',
  'slug': 'nail-art-minimal-aura',
  'categoria': 'Nail art',
  'descripcion': 'Diseños finos, líneas, puntos, francés moderno o detalles delicados para elevar el look '
                 'sin recargar.',
  'precio': 22990,
  'stock': 12,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/3997386/pexels-photo-3997386.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Diseño',
  'tono': 'Minimal chic',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'nail-art-evento-glam',
  'nombre': 'Nail Art Evento Glam',
  'slug': 'nail-art-evento-glam',
  'categoria': 'Nail art',
  'descripcion': 'Diseño especial para graduación, matrimonio, cumpleaños o sesión de fotos. Incluye '
                 'propuesta de tono y terminación.',
  'precio': 35990,
  'stock': 7,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/704815/pexels-photo-704815.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Evento',
  'tono': 'Glam personalizado',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'pedicure-spa-aura',
  'nombre': 'Pedicure Spa Aura',
  'slug': 'pedicure-spa-aura',
  'categoria': 'Servicios',
  'descripcion': 'Limpieza, hidratación, esmaltado y sensación spa para pies cuidados con una experiencia '
                 'ordenada y premium.',
  'precio': 17990,
  'stock': 10,
  'activo': True,
  'imagen': 'https://images.unsplash.com/photo-1519014816548-bf5fe059798b?auto=format&fit=crop&w=900&q=80',
  'badge': 'Spa',
  'tono': 'Soft care',
  'image_credit': 'Unsplash · imagen referencial libre'},
 {'id': 'pack-amigas-studio',
  'nombre': 'Pack Amigas Studio',
  'slug': 'pack-amigas-studio',
  'categoria': 'Packs',
  'descripcion': 'Reserva doble para dos clientas. Perfecto para referidos, stories y reservas grupales con '
                 'total claro.',
  'precio': 42990,
  'stock': 4,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/3997391/pexels-photo-3997391.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Promo',
  'tono': 'Dúo boutique',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'kit-cuticula-brillo',
  'nombre': 'Kit Cutícula & Brillo',
  'slug': 'kit-cuticula-brillo',
  'categoria': 'Cuidado de uñas',
  'descripcion': 'Aceite de cutícula, lima suave y guía de cuidado para mantener la manicure brillante por '
                 'más días.',
  'precio': 14990,
  'stock': 14,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/3738349/pexels-photo-3738349.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Kit',
  'tono': 'Care glow',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'aceite-cuticula-rose-gold',
  'nombre': 'Aceite Cutícula Rose Gold',
  'slug': 'aceite-cuticula-rose-gold',
  'categoria': 'Cuidado de uñas',
  'descripcion': 'Complemento de venta cruzada para hidratar cutículas y dar acabado saludable después del '
                 'servicio.',
  'precio': 8990,
  'stock': 18,
  'activo': True,
  'imagen': 'https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=900&q=80',
  'badge': 'Nuevo',
  'tono': 'Rose gold',
  'image_credit': 'Unsplash · imagen referencial libre'},
 {'id': 'esmalte-nude-capsula',
  'nombre': 'Esmalte Nude Cápsula',
  'slug': 'esmalte-nude-capsula',
  'categoria': 'Esmaltes',
  'descripcion': 'Tono nude versátil para looks limpios, francesas y manicures de oficina. Producto ideal '
                 'para carrito adicional.',
  'precio': 6990,
  'stock': 21,
  'activo': True,
  'imagen': 'https://images.unsplash.com/photo-1596462502278-27bfdc403348?auto=format&fit=crop&w=900&q=80',
  'badge': 'Tono',
  'tono': 'Nude cápsula',
  'image_credit': 'Unsplash · imagen referencial libre'},
 {'id': 'esmalte-rojo-atelier',
  'nombre': 'Esmalte Rojo Studio',
  'slug': 'esmalte-rojo-atelier',
  'categoria': 'Esmaltes',
  'descripcion': 'Rojo clásico, elegante y fotogénico para clientas que buscan una terminación intensa y '
                 'segura.',
  'precio': 7490,
  'stock': 17,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/3373736/pexels-photo-3373736.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Clásico',
  'tono': 'Rojo aura',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'retiro-esmaltado-clean',
  'nombre': 'Retiro Esmaltado Clean',
  'slug': 'retiro-esmaltado-clean',
  'categoria': 'Servicios',
  'descripcion': 'Retiro cuidadoso de producto anterior, limpieza y preparación para nuevo servicio sin '
                 'maltratar la uña.',
  'precio': 7990,
  'stock': 15,
  'activo': True,
  'imagen': 'https://images.pexels.com/photos/3997374/pexels-photo-3997374.jpeg?auto=compress&cs=tinysrgb&w=900',
  'badge': 'Clean',
  'tono': 'Preparación',
  'image_credit': 'Pexels · imagen referencial libre'},
 {'id': 'gift-card-aura',
  'nombre': 'Gift Card Aura Nails',
  'slug': 'gift-card-aura',
  'categoria': 'Packs',
  'descripcion': 'Tarjeta de regalo para manicure, nail art o productos. Buena opción para fechas especiales '
                 'y campañas.',
  'precio': 25000,
  'stock': 30,
  'activo': True,
  'imagen': 'https://images.unsplash.com/photo-1512496015851-a90fb38ba796?auto=format&fit=crop&w=900&q=80',
  'badge': 'Regalo',
  'tono': 'Experiencia Aura',
  'image_credit': 'Unsplash · imagen referencial libre'}]


def safe_json(response: requests.Response) -> Any:
    try:
        return response.json()
    except Exception:
        return response.text[:300]


def pocketbase_health() -> dict[str, Any]:
    try:
        r = requests.get(f"{PB_URL}/api/health", timeout=2)
        return {"url": PB_URL, "online": r.ok, "status_code": r.status_code, "data": safe_json(r)}
    except Exception as exc:
        return {"url": PB_URL, "online": False, "error": str(exc)}


def list_records(collection: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    try:
        r = requests.get(f"{PB_URL}/api/collections/{collection}/records", params=params or {}, timeout=6)
        if not r.ok:
            return []
        return r.json().get("items", [])
    except Exception:
        return []


def create_record(collection: str, payload: dict[str, Any]) -> dict[str, Any]:
    r = requests.post(f"{PB_URL}/api/collections/{collection}/records", json=payload, timeout=8)
    r.raise_for_status()
    return r.json()


def productos() -> list[dict[str, Any]]:
    items = list_records("productos", {"filter": "activo=true", "sort": "-created"})
    return items or DEMO_PRODUCTOS


def admin_resumen() -> dict[str, Any]:
    items = productos()
    stock_bajo_items = [p for p in items if int(p.get("stock") or 0) <= 5]
    pedidos = list_records("pedidos", {"sort": "-created", "perPage": 50})
    modo = "pocketbase" if pedidos else "sqlite"
    if not pedidos:
        pedidos = list_orders(50)
    ventas_dia = sum(float(p.get("total") or 0) for p in pedidos) if pedidos else 125500
    pedidos_dia = len(pedidos) if pedidos else 4
    return {
        "ventas_dia": ventas_dia,
        "pedidos_dia": pedidos_dia,
        "productos_activos": len([p for p in items if p.get("activo", True)]),
        "stock_bajo": len(stock_bajo_items),
        "stock_bajo_items": stock_bajo_items[:5],
        "modo": modo if pedidos else "demo",
    }
