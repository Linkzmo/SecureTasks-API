from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from uuid import uuid4, UUID

app = FastAPI()

class Item(BaseModel):
    id: Optional[UUID] = None
    name: str
    description: Optional[str] = None

# Armazenamento simples
items_db: List[Item] = []

@app.post("/items/", response_model=Item)
async def create_item(item: Item):
    item.id = uuid4()
    items_db.append(item)
    return item

@app.get("/items/", response_model=List[Item])
async def list_items():
    return items_db

@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: UUID):
    for item in items_db:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item não encontrado")

@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: UUID, updated: Item):
    for index, stored_item in enumerate(items_db):
        if stored_item.id == item_id:
            updated.id = item_id
            items_db[index] = updated
            return updated
    raise HTTPException(status_code=404, detail="Item não encontrado")

@app.delete("/items/{item_id}")
async def delete_item(item_id: UUID):
    for index, item in enumerate(items_db):
        if item.id == item_id:
            items_db.pop(index)
            return {"status": "removido com sucesso"}
    raise HTTPException(status_code=404, detail="Item não encontrado")
