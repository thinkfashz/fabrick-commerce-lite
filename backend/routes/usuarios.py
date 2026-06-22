from fastapi import APIRouter

router = APIRouter()

@router.get("/me")
def usuario_actual_demo():
    return {"authenticated": False, "role": "visitante"}
