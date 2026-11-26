from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100, pattern=r"\S")
    price: float = Field(gt=0, allow_inf_nan=False)

class Item(ItemCreate):
    id: int


def create_app() -> FastAPI:
    app = FastAPI(title="Simple FastAPI app")
    items: dict[int, Item] = {}

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/items", response_model=Item, status_code=201)
    async def create_item(payload: ItemCreate) -> Item:
        item = Item(id=len(items) + 1, **payload.model_dump())
        items[item.id] = item
        return item

    @app.get("/items/{item_id}", response_model=Item)
    async def get_item(item_id: Annotated[int, Path(gt=0)]) -> Item:
        if item_id not in items:
            raise HTTPException(status_code=404, detail="Item not found")
        return items[item_id]

    return app


app = create_app()
