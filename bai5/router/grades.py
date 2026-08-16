from fastapi import APIRouter, Depends
from dependencies import require_roles
from models.user import User

router = APIRouter(prefix="/grades", tags=["Grades"])

@router.get("/me")
def view_my_grades(
    current_user: User = Depends(require_roles(["student", "training_manager", "admin"]))
):
    return {
        "user": current_user.full_name,
        "grades": {"Lập trình Python": 9.5, "Cơ sở dữ liệu": 8.8}
    }

@router.post("")
def input_grades(
    current_user: User = Depends(require_roles(["teacher", "training_manager", "admin"]))
):
    return {
        "message": "Nhập điểm thành công!",
        "updated_by": current_user.full_name
    }