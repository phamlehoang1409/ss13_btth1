from sqlalchemy.orm import Session
from models import MenuItem


def get_all(db: Session):
    return db.query(MenuItem).all()


def get_by_id(db: Session, item_id: int):
    return db.query(MenuItem).filter(MenuItem.id == item_id).first()


def get_by_code(db: Session, code: str):
    return db.query(MenuItem).filter(MenuItem.dish_code == code).first()


def create(db: Session, data):
    item = MenuItem(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update(db: Session, item, data):
    update_data = data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item):
    db.delete(item)
    db.commit()