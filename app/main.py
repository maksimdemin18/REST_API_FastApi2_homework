from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy.orm import Session

from app import auth, crud, models, schemas
from app.database import Base, engine, get_db
from app.dependencies import (
    get_current_user_optional,
    get_current_user_required,
    require_admin,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Advertisement Service",
    description="Сервис объявлений купли/продажи",
    version="2.0.0",
)


# -------------------------
# Auth
# -------------------------
@app.post("/login", response_model=schemas.TokenResponse, summary="Получить токен")
def login(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, login_data.username)
    if user is None or not auth.verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_access_token(user.id)
    return schemas.TokenResponse(
        access_token=access_token,
        expires_in=auth.ACCESS_TOKEN_EXPIRE_HOURS * 3600,
    )


# -------------------------
# Users
# -------------------------
@app.get(
    "/user",
    response_model=list[schemas.UserResponse],
    summary="Получить список пользователей",
)
def get_users(_: models.User = Depends(require_admin), db: Session = Depends(get_db)):
    return crud.get_users(db)


@app.get(
    "/user/{user_id}",
    response_model=schemas.UserResponse,
    summary="Получить пользователя по id",
)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@app.post(
    "/user",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать пользователя",
)
def create_user(
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(get_current_user_optional),
):
    existing_user = crud.get_user_by_username(db, user_data.username)
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this username already exists",
        )

    requested_role = user_data.role
    total_users = crud.count_users(db)

    # Неавторизованный пользователь может создать admin только если это самый первый пользователь в системе.
    if current_user is None:
        if requested_role == "admin" and total_users > 0:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to create admin",
            )
    else:
        if requested_role == "admin" and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to create admin",
            )

    return crud.create_user(db, user_data)


@app.patch(
    "/user/{user_id}",
    response_model=schemas.UserResponse,
    summary="Обновить пользователя",
)
def update_user(
    user_id: int,
    user_data: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_required),
):
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    if current_user.role != "admin" and user_data.role is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to change role",
        )

    if user_data.username is not None:
        existing_user = crud.get_user_by_username(db, user_data.username)
        if existing_user is not None and existing_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this username already exists",
            )

    return crud.update_user(db, user, user_data)


@app.delete(
    "/user/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить пользователя",
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_required),
):
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    crud.delete_user(db, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------------
# Advertisements
# -------------------------
@app.post(
    "/advertisement",
    response_model=schemas.AdvertisementResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать объявление",
)
def create_advertisement(
    advertisement_data: schemas.AdvertisementCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_required),
):
    return crud.create_advertisement(db, advertisement_data, current_user.id)


@app.get(
    "/advertisement",
    response_model=list[schemas.AdvertisementResponse],
    summary="Поиск объявлений",
)
def search_advertisements(
    title: Optional[str] = None,
    description: Optional[str] = None,
    author: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db),
):
    return crud.search_advertisements(
        db=db,
        title=title,
        description=description,
        author=author,
        min_price=min_price,
        max_price=max_price,
    )


@app.get(
    "/advertisement/{advertisement_id}",
    response_model=schemas.AdvertisementResponse,
    summary="Получить объявление по id",
)
def get_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    advertisement = crud.get_advertisement_by_id(db, advertisement_id)
    if advertisement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advertisement not found",
        )
    return advertisement


@app.patch(
    "/advertisement/{advertisement_id}",
    response_model=schemas.AdvertisementResponse,
    summary="Обновить объявление",
)
def update_advertisement(
    advertisement_id: int,
    advertisement_data: schemas.AdvertisementUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_required),
):
    advertisement = crud.get_advertisement_by_id(db, advertisement_id)
    if advertisement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advertisement not found",
        )

    if current_user.role != "admin" and advertisement.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    return crud.update_advertisement(db, advertisement, advertisement_data)


@app.delete(
    "/advertisement/{advertisement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить объявление",
)
def delete_advertisement(
    advertisement_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_required),
):
    advertisement = crud.get_advertisement_by_id(db, advertisement_id)
    if advertisement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advertisement not found",
        )

    if current_user.role != "admin" and advertisement.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    crud.delete_advertisement(db, advertisement)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
