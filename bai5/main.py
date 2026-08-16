from fastapi import FastAPI
from database import Base, engine
from router import admin, auth, grades, users

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hệ thống Xác thực & Phân quyền LMS")


app.include_router(auth.router)
app.include_router(grades.router)
app.include_router(users.router)