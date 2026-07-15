# Phần 1. Báo cáo lỗi cấu hình
# Lỗi 1. Quan hệ 1 - N (Department ↔ Student)
# Tên lỗi

# Lỗi back_populates không đồng bộ hai chiều.

# Vị trí gây lỗi
# students = relationship("Student", back_populates="department_id")
# Nguyên nhân

# back_populates phải tham chiếu tới tên relationship của model bên kia, không phải tên của khóa ngoại.

# Trong class Student

# department = relationship("Department", back_populates="students")

# Relationship bên Student có tên là

# department

# nhưng Department lại khai báo

# back_populates="department_id"

# Trong khi

# department_id

# chỉ là một Column, không phải relationship.

# Do đó SQLAlchemy không thể đồng bộ hai chiều.

# Cách khắc phục

# Sửa

# students = relationship("Student", back_populates="department_id")

# thành

# students = relationship("Student", back_populates="department")
# Lỗi 2. Quan hệ 1 - 1 (Student ↔ Profile)
# Tên lỗi

# Quan hệ 1-1 bị cấu hình thành 1-N.

# Vị trí gây lỗi
# profile = relationship("Profile", back_populates="student")

# và

# student_id = Column(Integer, ForeignKey("students.id"))
# Nguyên nhân

# Muốn quan hệ 1-1 thì cần:

# Ở tầng ORM

# uselist=False

# để SQLAlchemy hiểu Student chỉ có đúng một Profile.

# Ở tầng Database

# Khóa ngoại

# student_id

# phải có

# unique=True

# nếu không một Student có thể có nhiều Profile.

# Hiện tại

# student_id

# không unique

# và

# relationship()

# không có

# uselist=False

# nên SQLAlchemy hiểu đây là quan hệ 1-N.

# Cách khắc phục

# Sửa

# profile = relationship("Profile", back_populates="student")

# thành

# profile = relationship(
#     "Profile",
#     back_populates="student",
#     uselist=False
# )

# và

# student_id = Column(Integer, ForeignKey("students.id"))

# thành

# student_id = Column(
#     Integer,
#     ForeignKey("students.id"),
#     unique=True
# )
# Lỗi 3. Quan hệ N - N (Student ↔ Course)
# Tên lỗi

# Thiếu khai báo bảng trung gian trong relationship.

# Vị trí gây lỗi

# Trong Student

# courses = relationship("Course", back_populates="students")

# Trong Course

# students = relationship("Student", back_populates="courses")
# Nguyên nhân

# Quan hệ nhiều-nhiều luôn phải khai báo

# secondary=student_course

# Nếu không SQLAlchemy không biết sử dụng bảng nào để liên kết hai bảng.

# Mặc dù bảng

# student_course

# đã được tạo nhưng không được sử dụng.

# Vì vậy ORM sẽ báo lỗi khi mapping hoặc truy vấn.

# Cách khắc phục

# Student

# courses = relationship(
#     "Course",
#     secondary=student_course,
#     back_populates="students"
# )

# Course

# students = relationship(
#     "Student",
#     secondary=student_course,
#     back_populates="courses"
# )
# Tổng hợp 3 lỗi
# Quan hệ	Lỗi	Sửa thành
# 1-N	back_populates="department_id"	back_populates="department"
# 1-1	Thiếu uselist=False, thiếu unique=True	Thêm uselist=False, unique=True
# N-N	Thiếu secondary=student_course	Thêm secondary=student_course ở cả hai phía
# Phần 2. Source code đã sửa hoàn chỉnh
from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from database import Base

# Bảng trung gian
student_course = Table(
    "student_course",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id"), primary_key=True)
)


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)

    # Quan hệ 1 - N
    students = relationship(
        "Student",
        back_populates="department"
    )


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)

    department_id = Column(
        Integer,
        ForeignKey("departments.id")
    )

    department = relationship(
        "Department",
        back_populates="students"
    )

    # Quan hệ 1 - 1
    profile = relationship(
        "Profile",
        back_populates="student",
        uselist=False
    )

    # Quan hệ N - N
    courses = relationship(
        "Course",
        secondary=student_course,
        back_populates="students"
    )


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    bio = Column(String(255))

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        unique=True
    )

    student = relationship(
        "Student",
        back_populates="profile"
    )


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)

    students = relationship(
        "Student",
        secondary=student_course,
        back_populates="courses"
    )

