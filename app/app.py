# app/app.py

from fastapi import FastAPI, Depends, HTTPException, status
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from lifespan import lifespan
from database import AsyncSessionLocal

import models
import schemas
from dependencies import get_db_session
from services import add_advert, get_advert, update_advert, delete_advert

app = FastAPI(
    title="Purchase and sale service",
    description="You can buy or sale here",
    version="0.0.1",
    lifespan=lifespan
)

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]


@app.post("/advertisement", response_model=schemas.CreateAdvResponse, summary="Создать новое объявление")
async def create_advertisement(
    adv_data: schemas.CreateAdvRequest,
    session: SessionDep # <--  Используем нашу зависимость (создание сессии для подключения к базе)
):
    # Используем функцию из services.py
    new_adv = await add_advert(session, models.Advertisement, adv_data)
    return schemas.CreateAdvResponse(id=new_adv.id)


@app.get("/advertisement/{advertisement_id}", response_model=schemas.GetAdvResponse, summary="Получить объявление по ID")
async def get_advertisement(
    advertisement_id: int,
    session: SessionDep
):
    # Используем функцию из services.py
    adv = await get_advert(session, models.Advertisement, advertisement_id)
    # Преобразуем ORM-модель в словарь и затем в Pydantic-схему
    return schemas.GetAdvResponse(**adv.to_dict())



@app.get("/advertisement?{query_string}", response_model=schemas.GetAdvResponse, summary="Получить объявление по полю")
async def get_advertisement_by_field(
    query_string: str,
    session: SessionDep
):
    # Используем функцию из services.py
    adv = await get_advert_by_field(session, models.Advertisement, query_string)
    # Преобразуем ORM-модель в словарь и затем в Pydantic-схему
    return schemas.GetAdvResponse(**adv.to_dict())



@app.patch("/advertisement/{advertisement_id}", response_model=schemas.UpdateAdvResponse, summary="Обновить объявление по ID")
async def update_advertisement(
    advertisement_id: int,
    update_data: schemas.UpdateAdvRequest,
    session: SessionDep # <--  Используем нашу зависимость (создание сессии для подключения к базе)
):
    update_adv = await update_advert(session, models.Advertisement, advertisement_id, update_data)
    return schemas.UpdateAdvResponse(**update_adv.to_dict())


@app.delete("/advertisement/{advertisement_id}", response_model=schemas.OKResponse, summary="Удалить объявление")
async def delete_advertisement(
    advertisement_id: int,
    session: SessionDep # <--  Используем нашу зависимость (создание сессии для подключения к базе)
):
    await delete_advert(session, models.Advertisement, advertisement_id)
    return schemas.OKResponse()