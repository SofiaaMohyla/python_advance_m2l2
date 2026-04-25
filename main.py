import uvicorn
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional

from starlette import status
from starlette.requests import Request
from starlette.templating import Jinja2Templates

from db import users
from schemas import UserCreate, User

app = FastAPI()
templates = Jinja2Templates(directory="templates")
# Список користувачів

@app.get("/")
def read_root(request: Request):
    # Дані, які будуть передані в шаблон
    data = {"message": "Hello, World!"}
    # Відображення сторінки з використанням Jinja2
    return templates.TemplateResponse("index.html", {"request": request, "data": data, "users": users})

next_id = 4


# Створення нового користувача
@app.post("/users/", response_model=User)
async def create_user(user: UserCreate):
    global next_id

    # Перевірка унікальності email
    if any(u["email"] == user.email for u in users):
        raise HTTPException(status_code=400, detail="Користувач з таким email вже існує")

    user_dict = user.model_dump()
    user_dict["id"] = next_id
    next_id += 1

    users.append(user_dict)
    return user_dict

# Отримання всіх користувачів або фільтр за містом
@app.get("/users/", response_model=List[User])
async def get_users(city: Optional[str] = Query(None, description="Фільтр за містом"),):
    return users

# Оновлення користувача за ID
@app.put("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_data: UserCreate):
    for u in users:
        if u["id"] == user_id:
            u.update(user_data.model_dump())
            return u
    raise HTTPException(status_code=404, detail="Користувача не знайдено")

# Видалення користувача за ID
@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    for u in users:
        if u["id"] == user_id:
            users.remove(u)
            return {"message": "Користувача видалено"}
    raise HTTPException(status_code=404, detail="Користувача не знайдено")


if __name__ == "__main__":
    uvicorn.run(app)