from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from pathlib import Path

from routers import character_router, sprite_router, settings_router
from core.config import settings
from core.database import init_db

app = FastAPI(
    title="AI Game Assets Creator",
    description="AI-powered game assets generation platform",
    version="0.1.0"
)

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8923"],  # React开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册路由
app.include_router(character_router.router, prefix="/api/characters", tags=["characters"])
app.include_router(sprite_router.router, prefix="/api/sprites", tags=["sprites"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["settings"])

@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    await init_db()
    
@app.get("/")
async def root():
    """根路径"""
    return {"message": "AI Game Assets Creator API", "version": "0.1.0"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

# 使用 uvicorn main:app --host 0.0.0.0 --port 8293 --reload 启动
