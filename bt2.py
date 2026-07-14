# Phần 1: Báo cáo lỗi
# Lỗi 1: Không kiểm tra người dùng có tồn tại
# Dữ liệu test
# POST /users/5/profile
# {
#     "full_name": "Lê Văn A",
#     "phone": "0909999999",
#     "address": "Hồ Chí Minh"
# }
# Kết quả thực tế

# API vẫn tạo hồ sơ:

# {
#     "id": 2,
#     "full_name": "Lê Văn A",
#     "phone": "0909999999",
#     "address": "Hồ Chí Minh",
#     "user_id": 5
# }
# Kết quả mong đợi
# {
#     "detail": "Người dùng không tồn tại"
# }

# HTTP Status:

# 404 Not Found
# Nguyên nhân

# Code không kiểm tra user_id có tồn tại trong danh sách users.

# Đoạn code cần sửa
# user = next(
#     (
#         user
#         for user in users
#         if user["id"] == user_id
#     ),
#     None
# )

# if user is None:
#     raise HTTPException(
#         status_code=404,
#         detail="Người dùng không tồn tại"
#     )
# Lỗi 2: Kiểm tra sai khóa liên kết

# Code hiện tại:

# if profile["id"] == user_id

# Trong quan hệ 1-1 phải kiểm tra:

# profile["user_id"] == user_id
# Dữ liệu test

# Hiện có:

# profiles = [
#     {
#         "id":10,
#         "user_id":1
#     }
# ]

# Gửi

# POST /users/1/profile
# Kết quả thực tế

# Vẫn tạo thêm hồ sơ mới cho user 1.

# Kết quả mong đợi
# {
#     "detail":"Người dùng đã có hồ sơ"
# }
# Nguyên nhân

# Đang so sánh

# profile["id"]

# thay vì

# profile["user_id"]
# Đoạn code cần sửa
# existing_profile = next(
#     (
#         profile
#         for profile in profiles
#         if profile["user_id"] == user_id
#     ),
#     None
# )
# Lỗi 3: Kiểm tra trùng số điện thoại sai

# Hiện tại

# profile["phone"] == profile_data.phone
# and profile["user_id"] == user_id

# Điều này chỉ cấm trùng số điện thoại của cùng một người dùng.

# Đề bài yêu cầu

# Số điện thoại không được trùng trong toàn hệ thống.

# Dữ liệu test
# POST /users/2/profile
# {
#     "full_name":"Trần Thị Bình",
#     "phone":"0901000001",
#     "address":"Đà Nẵng"
# }
# Kết quả thực tế

# Tạo thành công.

# Kết quả mong đợi
# {
#     "detail":"Số điện thoại đã được sử dụng"
# }
# Nguyên nhân

# Đang kiểm tra thêm điều kiện

# profile["user_id"] == user_id
# Đoạn code cần sửa
# duplicated_phone = next(
#     (
#         profile
#         for profile in profiles
#         if profile["phone"] == profile_data.phone
#     ),
#     None
# )
# Phần 2: Source code đã sửa
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()


class UserProfileCreate(BaseModel):
    full_name: str
    phone: str
    address: str | None = None


users = [
    {
        "id": 1,
        "username": "nguyenvanan",
        "email": "an@gmail.com"
    },
    {
        "id": 2,
        "username": "tranthibinh",
        "email": "binh@gmail.com"
    }
]

profiles = [
    {
        "id": 10,
        "full_name": "Nguyễn Văn An",
        "phone": "0901000001",
        "address": "Hà Nội",
        "user_id": 1
    }
]


@app.get("/users")
def get_users():
    return users


@app.get("/profiles")
def get_profiles():
    return profiles


@app.post(
    "/users/{user_id}/profile",
    status_code=status.HTTP_201_CREATED
)
def create_profile(
    user_id: int,
    profile_data: UserProfileCreate
):

    # Kiểm tra người dùng tồn tại
    user = next(
        (
            user
            for user in users
            if user["id"] == user_id
        ),
        None
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="Người dùng không tồn tại"
        )

    # Kiểm tra người dùng đã có hồ sơ chưa
    existing_profile = next(
        (
            profile
            for profile in profiles
            if profile["user_id"] == user_id
        ),
        None
    )

    if existing_profile:
        raise HTTPException(
            status_code=409,
            detail="Người dùng đã có hồ sơ"
        )

    # Kiểm tra số điện thoại trùng
    duplicated_phone = next(
        (
            profile
            for profile in profiles
            if profile["phone"] == profile_data.phone
        ),
        None
    )

    if duplicated_phone:
        raise HTTPException(
            status_code=409,
            detail="Số điện thoại đã được sử dụng"
        )

    # Tạo hồ sơ
    new_profile = {
        "id": len(profiles) + 1,
        "full_name": profile_data.full_name,
        "phone": profile_data.phone,
        "address": profile_data.address,
        "user_id": user_id
    }

    profiles.append(new_profile)

    return new_profile