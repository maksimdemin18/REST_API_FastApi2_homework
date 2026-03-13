from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app import auth, models, schemas


# -------------------------
# Users
# -------------------------
def get_users(db: Session):
    return db.query(models.User).order_by(models.User.id.asc()).all()


def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def count_users(db: Session) -> int:
    return db.query(models.User).count()


def create_user(db: Session, user_data: schemas.UserCreate) -> models.User:
    user = models.User(
        username=user_data.username,
        hashed_password=auth.hash_password(user_data.password),
        role=user_data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user: models.User, user_data: schemas.UserUpdate) -> models.User:
    values = user_data.model_dump(exclude_unset=True)

    if "username" in values:
        user.username = values["username"]

    if "password" in values:
        user.hashed_password = auth.hash_password(values["password"])

    if "role" in values:
        user.role = values["role"]

    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user: models.User) -> None:
    db.delete(user)
    db.commit()


# -------------------------
# Advertisements
# -------------------------
def create_advertisement(
    db: Session,
    advertisement_data: schemas.AdvertisementCreate,
    author_id: int,
) -> models.Advertisement:
    advertisement = models.Advertisement(
        title=advertisement_data.title,
        description=advertisement_data.description,
        price=advertisement_data.price,
        author_id=author_id,
    )
    db.add(advertisement)
    db.commit()
    db.refresh(advertisement)
    return (
        db.query(models.Advertisement)
        .options(joinedload(models.Advertisement.owner))
        .filter(models.Advertisement.id == advertisement.id)
        .first()
    )


def get_advertisement_by_id(db: Session, advertisement_id: int) -> Optional[models.Advertisement]:
    return (
        db.query(models.Advertisement)
        .options(joinedload(models.Advertisement.owner))
        .filter(models.Advertisement.id == advertisement_id)
        .first()
    )


def update_advertisement(
    db: Session,
    advertisement: models.Advertisement,
    advertisement_data: schemas.AdvertisementUpdate,
) -> models.Advertisement:
    values = advertisement_data.model_dump(exclude_unset=True)

    for field_name, field_value in values.items():
        setattr(advertisement, field_name, field_value)

    db.commit()
    db.refresh(advertisement)
    return (
        db.query(models.Advertisement)
        .options(joinedload(models.Advertisement.owner))
        .filter(models.Advertisement.id == advertisement.id)
        .first()
    )


def delete_advertisement(db: Session, advertisement: models.Advertisement) -> None:
    db.delete(advertisement)
    db.commit()


def search_advertisements(
    db: Session,
    title: Optional[str] = None,
    description: Optional[str] = None,
    author: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
):
    query = db.query(models.Advertisement).options(joinedload(models.Advertisement.owner))

    if title:
        query = query.filter(models.Advertisement.title.ilike(f"%{title}%"))

    if description:
        query = query.filter(models.Advertisement.description.ilike(f"%{description}%"))

    if author:
        query = query.join(models.Advertisement.owner).filter(models.User.username.ilike(f"%{author}%"))

    if min_price is not None:
        query = query.filter(models.Advertisement.price >= min_price)

    if max_price is not None:
        query = query.filter(models.Advertisement.price <= max_price)

    return query.order_by(models.Advertisement.id.asc()).all()
