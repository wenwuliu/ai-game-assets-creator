from pydantic_settings import BaseSettings
from pathlib import Path
import os

class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    APP_NAME: str = "AI Game Assets Creator"
    VERSION: str = "0.1.0"
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./game_assets.db"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379"
    
    # 文件存储配置
    UPLOAD_DIR: str = "uploads"
    OUTPUT_DIR: str = "outputs"
    TEMP_DIR: str = "temp"
    
    # 火山引擎API配置
    VOLCENGINE_ACCESS_KEY: str = ""
    VOLCENGINE_SECRET_KEY: str = ""
    VOLCENGINE_REGION: str = "cn-north-1"
    
    # 火山引擎图片生成配置
    VOLCENGINE_IMAGE_API_URL: str = "https://open.volcengineapi.com"
    VOLCENGINE_IMAGE_MODEL: str = "volcengine_image_generation_v1"
    
    # 火山引擎视频生成配置
    VOLCENGINE_VIDEO_API_URL: str = "https://open.volcengineapi.com"
    VOLCENGINE_VIDEO_MODEL: str = "volcengine_video_generation_v1"
    
    # AI服务配置 (待集成)
    # STABLE_DIFFUSION_URL: str = "http://localhost:7860"  # 本地SD服务
    # VIDEO_GENERATION_URL: str = "http://localhost:7861"  # 视频生成服务
    
    # 任务配置
    MAX_CONCURRENT_TASKS: int = 3
    TASK_TIMEOUT: int = 300  # 5分钟
    
    # 文件大小限制
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# 创建配置实例
settings = Settings()

# 确保必要的目录存在
def ensure_directories():
    """确保必要的目录存在"""
    directories = [
        settings.UPLOAD_DIR,
        settings.OUTPUT_DIR,
        settings.TEMP_DIR
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

# 初始化时创建目录
ensure_directories()
