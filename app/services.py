# app/services.py

# Функция принимает сессию, класс ORM-модели и данные. Она будет создавать обьект, пытаться его сохранить,
# и если возникает ошибка уникальности данных, то функция превращает все это в "красивую" ошибку (статус 409-конфликт),
# если эти данные существуют. Для других ошибок мы пробрасываем исключение дальше, и сервер может вернуть 500 ошибку.
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from asyncpg.exceptions import UniqueViolationError

from sqlalchemy import select
from datetime import datetime, timezone

import models
import schemas

async def add_advert(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    adv_data: schemas.CreateAdvRequest
) -> models.Advertisement:

    """
    Универсальная функция для добавления записи в БД.
    """
    new_adv = orm_model(**adv_data.model_dump())
    session.add(new_adv)
    try:
        await session.commit()
        await session.refresh(new_adv)
        return new_adv
    except IntegrityError as e:
        await session.rollback()
        # Проверяем, является ли ошибка нарушением уникальности (код 23505 для PostgreSQL)
        if isinstance(e.orig, UniqueViolationError) and e.orig.pgcode == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"adv with such data already exists."
            )
        else:
            # Если это другая ошибка целостности, пробрасываем её дальше
            raise e

async def get_advert(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    adv_id: int
) -> models.Advertisement:
    """
    Получает запись по ID или выбрасывает 404.
    """
    stmt = select(orm_model).where(orm_model.id == adv_id)
    result = await session.execute(stmt)
    adv = result.scalar_one_or_none()
    if not adv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{orm_model.__name__} with id {adv_id} not found"
        )
    return adv


async def get_advert_by_field(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    adv_field: str
) -> models.Advertisement:
    for obj in orm_model:
        if obj == adv_field:
            stmt = select(orm_model).where(orm_model.obj == adv_field)
            result = await session.execute(stmt)
            adv = result.scalar_one_or_none()
            if not adv:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"{orm_model.__name__} with id {adv_id} not found"
                )
            return adv
        else:
            return "zzz"


async def update_advert(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    adv_id: int,
    update_data: schemas.UpdateAdvRequest
) -> models.Advertisement:
    """
    Обновляет запись. Если done=True, автоматически представляет finish_time.
    """
    adv = await get_advert(session, orm_model, adv_id)

    # Преобразуем update_data в словарь, исключая поля со значением None
    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(adv, key, value)

    # Если дело отмечено как выполненное, и finish_time еще нет, ставим тукущее время
    if update_dict.get('done') and adv.finish_time is None:
        adv.finish_time = datetime.now(timezone.utc)

    # Если дело снова стало невыполненным, сбрасываем finish_time
    if update_dict.get('done') is False:
        adv.finish_time = None

    await session.commit()
    await session.refresh(adv)
    return adv


async def delete_advert(
    session: AsyncSession,
    orm_model:type[models.Advertisement],
    adv_id: int
) -> None:
    """
    Удаляет запись
    """
    adv = await get_advert(session, orm_model, adv_id)
    await session.delete(adv)
    await session.commit()