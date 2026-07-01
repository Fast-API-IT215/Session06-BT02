from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List

app = FastAPI(title="API Quản Lý Học Viên - Rikkei Education")

# 1. Dữ liệu mẫu ban đầu
students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

# 2. Định nghĩa Pydantic Schemas kèm Validation theo yêu cầu điều kiện xử lý
class StudentCreate(BaseModel):
    code: str = Field(..., min_length=1, description="Mã học viên không được trống")
    name: str = Field(..., min_length=1, description="Tên học viên không được để trống")
    email: EmailStr = Field(..., description="Email phải đúng định dạng và không được trống")
    age: int = Field(..., gt=0, description="Tuổi phải lớn hơn 0")

class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, gt=0)

# ==================== ENDPOINTS ====================

# [POST] Thêm học viên mới
@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student_in: StudentCreate):
    # Điều kiện xử lý: code không được trùng
    for s in students:
        if s["code"] == student_in.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Mã học viên '{student_in.code}' đã tồn tại trong hệ thống."
            )
    
    new_id = max([s["id"] for s in students], default=0) + 1
    new_student = {
        "id": new_id,
        "code": student_in.code,
        "name": student_in.name,
        "email": student_in.email,
        "age": student_in.age
    }
    students.append(new_student)
    return {"message": "Thêm học viên thành công", "data": new_student}


# [GET] Lấy danh sách học viên + Tìm kiếm & Lọc nâng cao
@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None, description="Tìm theo name, code hoặc email"),
    min_age: Optional[int] = Query(None, description="Tuổi từ mức này trở lên"),
    max_age: Optional[int] = Query(None, description="Tuổi nhỏ hơn hoặc bằng mức này")
):
    filtered_students = students.copy()
    
    # Lọc theo keyword (không phân biệt chữ hoa chữ thường)
    if keyword:
        keyword_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students
            if keyword_lower in s["name"].lower() 
            or keyword_lower in s["code"].lower() 
            or keyword_lower in s["email"].lower()
        ]
        
    # Lọc theo độ tuổi tối thiểu
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
        
    # Lọc theo độ tuổi tối đa
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
        
    return {"total": len(filtered_students), "data": filtered_students}


# [GET] Lấy chi tiết học viên theo ID
@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return {"data": s}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Student not found"
    )


# [PUT] Cập nhật học viên theo ID
@app.put("/students/{student_id}")
def update_student(student_id: int, student_in: StudentUpdate):
    for s in students:
        if s["id"] == student_id:
            if student_in.name is not None:
                s["name"] = student_in.name
            if student_in.email is not None:
                s["email"] = student_in.email
            if student_in.age is not None:
                s["age"] = student_in.age
            return {"message": "Cập nhật thông tin thành công", "data": s}
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Student not found"
    )


# [DELETE] Xóa học viên theo ID
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            deleted_student = students.pop(index)
            return {"message": "Xóa học viên thành công", "data": deleted_student}
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Student not found"
    )