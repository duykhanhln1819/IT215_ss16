# Phần 1. Báo cáo lỗi cấu hình
# Lỗi 1. Quan hệ 1 - N (Department ↔ Student)
# Tên lỗi

# Lỗi cấu hình back_populates không đúng.

# Dòng code sai
# students = relationship("Student", back_populates="department_id")
# Nguyên nhân

# back_populates phải tham chiếu tới tên relationship ở model đối diện, không phải khóa ngoại.

# Trong Student:

# department = relationship("Department", back_populates="students")

# Relationship có tên là department, không phải department_id.

# Cách sửa
# students = relationship("Student", back_populates="department")
# Lỗi 2. Quan hệ 1 - 1 (Student ↔ Profile)
# Tên lỗi

# Quan hệ 1-1 bị cấu hình thành 1-N.

# Dòng code sai
# profile = relationship("Profile", back_populates="student")

# và

# student_id = Column(Integer, ForeignKey("students.id"))
# Nguyên nhân

# Để quan hệ là 1-1 cần:

# ORM phải có uselist=False
# Database phải có unique=True cho student_id

# Nếu thiếu hai cấu hình này thì một Student có thể có nhiều Profile.

# Cách sửa
# profile = relationship(
#     "Profile",
#     back_populates="student",
#     uselist=False
# )

# và

# student_id = Column(
#     Integer,
#     ForeignKey("students.id"),
#     unique=True
# )
# Lỗi 3. Quan hệ N - N (Student ↔ Course)
# Tên lỗi

# Thiếu khai báo bảng trung gian (secondary).

# Dòng code sai

# Trong Student

# courses = relationship("Course", back_populates="students")

# Trong Course

# students = relationship("Student", back_populates="courses")
# Nguyên nhân

# Quan hệ nhiều-nhiều bắt buộc phải khai báo bảng trung gian bằng tham số secondary.

# Nếu không, SQLAlchemy không biết dùng bảng nào để liên kết Student và Course.

# Cách sửa

# Trong Student

# courses = relationship(
#     "Course",
#     secondary=student_course,
#     back_populates="students"
# )

# Trong Course

# students = relationship(
#     "Student",
#     secondary=student_course,
#     back_populates="courses"
# )
# Phần 2. Source code đã sửa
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

    profile = relationship(
        "Profile",
        back_populates="student",
        uselist=False
    )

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