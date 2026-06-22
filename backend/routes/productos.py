from fastapi import APIRouter
from services.pocketbase import productos

router = APIRouter()

@router.get("")
def listar_productos():
    return {"items": productos()}
