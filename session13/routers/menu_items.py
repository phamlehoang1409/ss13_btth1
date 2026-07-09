from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import crud
import schemas
from datetime import datetime

router = APIRouter(prefix="/menu-items", tags=["Menu Items"])


def response(status, message, error, data, path):
    return {
        "statusCode": status,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("")
def create_item(item: schemas.MenuItemCreate, db: Session = Depends(get_db)):
    try:
        if crud.get_by_code(db, item.dish_code):
            return response(400, "Dish code already exists", "Bad Request", None, "/menu-items")

        data = crud.create(db, item)
        return response(201, "Thêm món ăn thành công", None,
                        schemas.MenuItemResponse.model_validate(data).model_dump(),
                        "/menu-items")
    except Exception:
        db.rollback()
        return response(500, "Internal Server Error", "Internal Server Error", None, "/menu-items")


@router.get("")
def get_all(db: Session = Depends(get_db)):
    data = crud.get_all(db)
    result = [schemas.MenuItemResponse.model_validate(i).model_dump() for i in data]
    return response(200, "Lấy danh sách thành công", None, result, "/menu-items")


@router.get("/{item_id}")
def get_one(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_by_id(db, item_id)

    if not item:
        return response(404, "Menu item not found", "Not Found", None, f"/menu-items/{item_id}")

    return response(
        200,
        "Lấy món ăn thành công",
        None,
        schemas.MenuItemResponse.model_validate(item).model_dump(),
        f"/menu-items/{item_id}"
    )


@router.put("/{item_id}")
def update_item(item_id: int,
                data: schemas.MenuItemUpdate,
                db: Session = Depends(get_db)):
    try:
        item = crud.get_by_id(db, item_id)

        if not item:
            return response(404, "Menu item not found", "Not Found", None, f"/menu-items/{item_id}")

        if data.dish_code:
            check = crud.get_by_code(db, data.dish_code)
            if check and check.id != item_id:
                return response(400, "Dish code already exists", "Bad Request", None, f"/menu-items/{item_id}")

        item = crud.update(db, item, data)

        return response(
            200,
            "Cập nhật món ăn thành công",
            None,
            schemas.MenuItemResponse.model_validate(item).model_dump(),
            f"/menu-items/{item_id}"
        )

    except Exception:
        db.rollback()
        return response(500, "Internal Server Error", "Internal Server Error", None, f"/menu-items/{item_id}")


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    try:
        item = crud.get_by_id(db, item_id)

        if not item:
            return response(404, "Menu item not found", "Not Found", None, f"/menu-items/{item_id}")

        crud.delete(db, item)

        return response(
            200,
            "Xóa món ăn thành công",
            None,
            None,
            f"/menu-items/{item_id}"
        )

    except Exception:
        db.rollback()
        return response(500, "Internal Server Error", "Internal Server Error", None, f"/menu-items/{item_id}")