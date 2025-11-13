from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from pathlib import Path
from datetime import timedelta
import uuid

from database import get_db, engine, Base
from models import User, Dish, Tag
import schemas
from auth import (
    authenticate_user,
    create_access_token,
    get_password_hash,
    get_current_user,
    get_current_admin_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

# Создание таблиц
Base.metadata.create_all(bind=engine)

# Создание приложения
app = FastAPI(title="Food Registry API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Статические файлы для изображений
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# === AUTH ENDPOINTS ===

@app.post("/api/auth/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Регистрация нового пользователя.
    Первый зарегистрированный пользователь становится админом.
    """
    # Проверка, существует ли пользователь
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    # Проверка, есть ли уже пользователи (первый становится админом)
    is_first_user = db.query(User).count() == 0

    # Создание пользователя
    user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        is_admin=is_first_user
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@app.post("/api/auth/login", response_model=schemas.Token)
def login(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    """Вход пользователя"""
    user = authenticate_user(db, login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@app.get("/api/auth/me", response_model=schemas.User)
def get_me(current_user: User = Depends(get_current_user)):
    """Получение информации о текущем пользователе"""
    return current_user


# === TAGS ENDPOINTS ===

@app.get("/api/tags", response_model=List[schemas.Tag])
def get_tags(db: Session = Depends(get_db)):
    """Получение всех тегов"""
    tags = db.query(Tag).order_by(Tag.name).all()
    return tags


@app.post("/api/tags", response_model=schemas.Tag, status_code=status.HTTP_201_CREATED)
def create_tag(
    tag_data: schemas.TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Создание нового тега (только для админа)"""
    # Проверка на существование
    existing_tag = db.query(Tag).filter(Tag.name == tag_data.name).first()
    if existing_tag:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tag already exists"
        )

    tag = Tag(name=tag_data.name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


# === DISHES ENDPOINTS ===

@app.get("/api/dishes", response_model=schemas.DishListResponse)
def get_dishes(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    tags: Optional[str] = Query(None, description="Comma-separated tag names"),
    search: Optional[str] = Query(None, description="Search in dish names"),
    db: Session = Depends(get_db)
):
    """Получение списка блюд с фильтрацией и пагинацией"""
    query = db.query(Dish)

    # Фильтрация по тегам
    if tags:
        tag_names = [t.strip() for t in tags.split(",") if t.strip()]
        if tag_names:
            query = query.join(Dish.tags).filter(Tag.name.in_(tag_names)).distinct()

    # Поиск по названию
    if search:
        query = query.filter(Dish.name.ilike(f"%{search}%"))

    # Подсчет общего количества
    total = query.count()

    # Пагинация
    offset = (page - 1) * limit
    dishes = query.order_by(Dish.created_at.desc()).offset(offset).limit(limit).all()

    # Расчет количества страниц
    pages = (total + limit - 1) // limit

    return {
        "items": dishes,
        "total": total,
        "page": page,
        "pages": pages
    }


@app.get("/api/dishes/{dish_id}", response_model=schemas.Dish)
def get_dish(dish_id: int, db: Session = Depends(get_db)):
    """Получение одного блюда по ID"""
    dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dish not found"
        )
    return dish


@app.post("/api/dishes", response_model=schemas.Dish, status_code=status.HTTP_201_CREATED)
async def create_dish(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    calories: Optional[float] = Form(None),
    tag_ids: str = Form("[]"),  # JSON array as string
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Создание нового блюда (только для админа)"""
    import json

    # Парсинг tag_ids
    try:
        tag_id_list = json.loads(tag_ids)
    except:
        tag_id_list = []

    # Сохранение изображения
    image_path = None
    if image and image.filename:
        # Генерация уникального имени файла
        file_extension = Path(image.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = UPLOAD_DIR / unique_filename

        # Сохранение файла
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        image_path = f"/uploads/{unique_filename}"

    # Получение тегов
    tags = db.query(Tag).filter(Tag.id.in_(tag_id_list)).all() if tag_id_list else []

    # Создание блюда
    dish = Dish(
        name=name,
        description=description,
        calories=calories,
        image_path=image_path,
        tags=tags
    )

    db.add(dish)
    db.commit()
    db.refresh(dish)

    return dish


@app.put("/api/dishes/{dish_id}", response_model=schemas.Dish)
async def update_dish(
    dish_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    calories: Optional[float] = Form(None),
    tag_ids: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Обновление блюда (только для админа)"""
    import json

    dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dish not found"
        )

    # Обновление полей
    if name is not None:
        dish.name = name
    if description is not None:
        dish.description = description
    if calories is not None:
        dish.calories = calories

    # Обновление тегов
    if tag_ids is not None:
        try:
            tag_id_list = json.loads(tag_ids)
            tags = db.query(Tag).filter(Tag.id.in_(tag_id_list)).all() if tag_id_list else []
            dish.tags = tags
        except:
            pass

    # Обновление изображения
    if image and image.filename:
        # Удаление старого изображения
        if dish.image_path:
            old_file_path = Path("." + dish.image_path)
            if old_file_path.exists():
                old_file_path.unlink()

        # Сохранение нового
        file_extension = Path(image.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = UPLOAD_DIR / unique_filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        dish.image_path = f"/uploads/{unique_filename}"

    db.commit()
    db.refresh(dish)

    return dish


@app.delete("/api/dishes/{dish_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dish(
    dish_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Удаление блюда (только для админа)"""
    dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dish not found"
        )

    # Удаление файла изображения
    if dish.image_path:
        file_path = Path("." + dish.image_path)
        if file_path.exists():
            file_path.unlink()

    db.delete(dish)
    db.commit()

    return None


# === ROOT ===

@app.get("/")
def root():
    return {"message": "Food Registry API", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
