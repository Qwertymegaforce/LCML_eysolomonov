from fastapi import APIRouter


router = APIRouter(tags=["Predict"])


@router.get("/predict/{text}")
def predict(text: str):
    return {"echo": text}