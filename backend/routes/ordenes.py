from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from services.localdb import create_order
from services.pocketbase import create_record, pocketbase_health

router = APIRouter()

class Orden(BaseModel):
    cliente_nombre: str = Field(min_length=2)
    cliente_contacto: str = Field(min_length=5)
    whatsapp: str = Field(min_length=5)
    direccion: str = Field(min_length=5)
    metodo_entrega: str = Field(min_length=3)
    metodo_pago: str = Field(min_length=3)
    items: list[dict]
    total: float = Field(ge=0)

@router.post("")
def crear_orden(orden: Orden):
    pb = pocketbase_health()
    payload = {**orden.model_dump(), "estado": "pendiente"}
    if not pb.get("online"):
        saved = create_order(payload)
        return {"ok": True, "modo": "sqlite", "orden": saved, "aviso": "PocketBase no está online; pedido persistido en SQLite local."}
    try:
        return {"ok": True, "modo": "pocketbase", "orden": create_record("pedidos", payload)}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"No se pudo guardar en PocketBase: {exc}")
