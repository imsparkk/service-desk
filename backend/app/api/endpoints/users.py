from fastapi import APIRouter

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.get("/{user_uuid}")
async def get_user(user_uuid: str):
    return {"user_uuid": user_uuid}