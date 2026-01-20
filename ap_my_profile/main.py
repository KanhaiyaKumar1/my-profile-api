from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ap_my_profile.db_async import connect_to_mongo, close_mongo_connection, setup_indexes

from ap_my_profile.config import settings
from ap_my_profile.routers import otp, router, user
from ap_my_profile.routers import otp, user
from ap_my_profile.routers import auth

app = FastAPI()

origins = [
    settings.CLIENT_ORIGIN,
]
app.include_router(router.router)
app.include_router(otp.router)
app.include_router(user.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(router.router, tags=['Auth'], prefix='/api/auth')
app.include_router(user.router, tags=['Users'], prefix='/api/users')


@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()
    await setup_indexes() 

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()


@app.get("/get")
def root():
    return {"message": "Welcome to FastAPI with MongoDB"}
