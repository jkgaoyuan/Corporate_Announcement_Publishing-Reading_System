from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
async def login_placeholder():
    return {"code": 200, "message": "ok", "data": None}
