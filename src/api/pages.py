from fastapi import APIRouter

router = APIRouter(prefix="/pages", tags=["Pages"])

@router.get("/about/")
async def about():
    return {"message": "Страница 'О проекте'"}

@router.get("/rules/")
async def rules():
    return {"message": "Страница 'Правила'"}
