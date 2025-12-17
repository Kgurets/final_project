from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.core.database import engine, Base
from backend.app.api.routes import auth as auth_routes
from backend.app.api.routes import users as users_routes
from backend.app.api.routes import posts as posts_routes
from backend.app.api.routes import comments as comments_routes
from backend.app.api.routes import categories as categories_routes
from backend.app.api.routes import html_routes


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(html_routes.router)
app.include_router(auth_routes.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(users_routes.router, prefix=f"{settings.API_V1_STR}/users", tags=["users"])
app.include_router(posts_routes.router, prefix=f"{settings.API_V1_STR}/posts", tags=["posts"])
app.include_router(comments_routes.router, prefix=f"{settings.API_V1_STR}/comments", tags=["comments"])
app.include_router(categories_routes.router, prefix=f"{settings.API_V1_STR}/categories", tags=["categories"])


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)



