from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
async def login_placeholder():
    return {"msg": "ok"}
