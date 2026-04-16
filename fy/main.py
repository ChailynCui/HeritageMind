from fastapi import FastAPI

import models

from routers import admin, ai, auth, explore, user

app = FastAPI(title="fy")


@app.get("/hello")
async def hello():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(explore.router)
app.include_router(ai.router)
app.include_router(user.router)
app.include_router(admin.router)
