# Phần 1. Báo cáo lỗi
# Lỗi 1. Cho phép thêm sinh viên vào lớp không tồn tại
# Dữ liệu test
# POST /students

# {
#     "student_code": "SV003",
#     "full_name": "Nguyễn Văn C",
#     "class_id": 10
# }
# Kết quả thực tế
# {
#     "id":3,
#     "student_code":"SV003",
#     "full_name":"Nguyễn Văn C",
#     "class_id":10
# }

# Sinh viên vẫn được thêm.

# Kết quả mong đợi
# {
#     "detail":"Lớp học không tồn tại"
# }

# HTTP Status:

# 404 Not Found
# Nguyên nhân

# Đoạn code chỉ kiểm tra

# if classroom and classroom["status"] == "CLOSED":

# Nếu classroom = None thì điều kiện bằng False và chương trình tiếp tục chạy.

# Đoạn code cần sửa

# Thêm kiểm tra ngay sau khi tìm classroom.

# if classroom is None:
#     raise HTTPException(
#         status_code=404,
#         detail="Lớp học không tồn tại"
#     )
# Lỗi 2. Kiểm tra số lượng sinh viên sai

# Hiện tại:

# if classroom and len(current_students) > classroom["max_students"]:
# Dữ liệu test

# Lớp 1

# max_students = 2

# Hiện có

# SV001
# SV002

# Tiếp tục thêm

# {
#     "student_code":"SV003",
#     "full_name":"AAA",
#     "class_id":1
# }
# Kết quả thực tế

# Vẫn thêm thành công.

# Lớp có

# 3 sinh viên
# Kết quả mong đợi
# {
#     "detail":"Lớp học đã đủ số lượng"
# }
# Nguyên nhân

# Điều kiện đang là

# >

# Trong khi lớp đủ người rồi thì

# 2 > 2
# False

# Nên vẫn thêm.

# Đoạn code cần sửa
# if len(current_students) >= classroom["max_students"]:
#     raise HTTPException(
#         status_code=400,
#         detail="Lớp học đã đủ số lượng"
#     )
# Lỗi 3. Cho phép trùng mã sinh viên

# Hiện tại

# student["student_code"] == student_data.student_code
# and student["class_id"] == student_data.class_id

# Điều này nghĩa là chỉ cấm trùng mã trong cùng một lớp.

# Trong đề bài yêu cầu

# Mã sinh viên không được trùng trong toàn hệ thống.

# Dữ liệu test
# {
#     "student_code":"SV001",
#     "full_name":"ABC",
#     "class_id":2
# }
# Kết quả thực tế

# Không báo lỗi.

# Kết quả mong đợi
# {
#     "detail":"Mã sinh viên đã tồn tại"
# }

# HTTP

# 409 Conflict
# Nguyên nhân

# Đang kiểm tra

# student_code
# +
# class_id

# Thay vì chỉ kiểm tra

# student_code
# Đoạn code cần sửa
# duplicated_student = next(
#     (
#         student
#         for student in students
#         if student["student_code"] == student_data.student_code
#     ),
#     None
# )
# Phần 2. Source code đã sửa
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()


class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    class_id: int


classrooms = [
    {
        "id": 1,
        "name": "FastAPI Basic",
        "max_students": 2,
        "status": "OPEN"
    },
    {
        "id": 2,
        "name": "Python Foundation",
        "max_students": 3,
        "status": "CLOSED"
    }
]

students = [
    {
        "id": 1,
        "student_code": "SV001",
        "full_name": "Nguyễn Văn An",
        "class_id": 1
    },
    {
        "id": 2,
        "student_code": "SV002",
        "full_name": "Trần Minh Bình",
        "class_id": 1
    }
]


@app.get("/classrooms")
def get_classrooms():
    return classrooms


@app.get("/students")
def get_students():
    return students


@app.post(
    "/students",
    status_code=status.HTTP_201_CREATED
)
def create_student(student_data: StudentCreate):

    # Kiểm tra lớp học có tồn tại hay không
    classroom = next(
        (
            classroom
            for classroom in classrooms
            if classroom["id"] == student_data.class_id
        ),
        None
    )

    if classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )

    # Kiểm tra lớp đã đóng
    if classroom["status"] == "CLOSED":
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đóng"
        )

    # Kiểm tra số lượng sinh viên trong lớp
    current_students = [
        student
        for student in students
        if student["class_id"] == student_data.class_id
    ]

    if len(current_students) >= classroom["max_students"]:
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đủ số lượng"
        )

    # Kiểm tra mã sinh viên trùng trong toàn hệ thống
    duplicated_student = next(
        (
            student
            for student in students
            if student["student_code"] == student_data.student_code
        ),
        None
    )

    if duplicated_student:
        raise HTTPException(
            status_code=409,
            detail="Mã sinh viên đã tồn tại"
        )

    # Thêm sinh viên
    new_student = {
        "id": len(students) + 1,
        "student_code": student_data.student_code,
        "full_name": student_data.full_name,
        "class_id": student_data.class_id
    }

    students.append(new_student)

    return new_student