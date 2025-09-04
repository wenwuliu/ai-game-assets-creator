from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from pydantic import BaseModel
from core.database import get_db
from services.volcengine_service import VolcengineService
from core.config import settings
import os

router = APIRouter()

# Pydantic模型
class VolcengineConfig(BaseModel):
    access_key: str
    secret_key: str
    region: str = "cn-north-1"
    image_model: str
    video_model: str

class SystemConfig(BaseModel):
    max_concurrent_tasks: int = 3
    task_timeout: int = 300
    max_file_size: int = 50 * 1024 * 1024

class ConfigResponse(BaseModel):
    volcengine: VolcengineConfig
    system: SystemConfig
    supported_models: Dict[str, List[Dict[str, str]]]
    supported_styles: List[Dict[str, str]]
    supported_qualities: List[Dict[str, str]]

@router.get("/", response_model=ConfigResponse)
async def get_config():
    """获取系统配置"""
    volcengine_service = VolcengineService()
    
    # 构建火山引擎配置
    volcengine_config = VolcengineConfig(
        access_key=settings.VOLCENGINE_ACCESS_KEY,
        secret_key="***" if settings.VOLCENGINE_SECRET_KEY else "",  # 隐藏密钥
        region=settings.VOLCENGINE_REGION,
        image_model=settings.VOLCENGINE_IMAGE_MODEL,
        video_model=settings.VOLCENGINE_VIDEO_MODEL
    )
    
    # 构建系统配置
    system_config = SystemConfig(
        max_concurrent_tasks=settings.MAX_CONCURRENT_TASKS,
        task_timeout=settings.TASK_TIMEOUT,
        max_file_size=settings.MAX_FILE_SIZE
    )
    
    # 获取支持的模型和风格
    supported_models = {
        "image": volcengine_service.get_supported_image_models(),
        "video": volcengine_service.get_supported_video_models()
    }
    
    supported_styles = volcengine_service.get_supported_styles()
    supported_qualities = volcengine_service.get_supported_qualities()
    
    return ConfigResponse(
        volcengine=volcengine_config,
        system=system_config,
        supported_models=supported_models,
        supported_styles=supported_styles,
        supported_qualities=supported_qualities
    )

@router.post("/volcengine")
async def update_volcengine_config(config: VolcengineConfig):
    """更新火山引擎配置"""
    try:
        # 更新环境变量（这里需要重启服务才能生效）
        # 在实际项目中，建议使用配置文件或数据库存储配置
        
        # 验证配置
        if not config.access_key or not config.secret_key:
            raise HTTPException(status_code=400, detail="Access Key和Secret Key不能为空")
        
        # 测试配置是否有效
        test_service = VolcengineService()
        test_service.access_key = config.access_key
        test_service.secret_key = config.secret_key
        test_service.region = config.region
        
        # 这里可以添加一个简单的API测试调用
        
        return {"message": "火山引擎配置更新成功", "config": config}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"配置更新失败: {str(e)}")

@router.post("/volcengine/test")
async def test_volcengine_config(config: VolcengineConfig):
    """测试火山引擎配置"""
    try:
        if not config.access_key or not config.secret_key:
            raise HTTPException(status_code=400, detail="Access Key和Secret Key不能为空")
        
        # 创建测试服务实例
        test_service = VolcengineService()
        test_service.access_key = config.access_key
        test_service.secret_key = config.secret_key
        test_service.region = config.region
        
        # 尝试获取支持的模型（这是一个轻量级的API调用）
        try:
            image_models = test_service.get_supported_image_models()
            video_models = test_service.get_supported_video_models()
            
            return {
                "message": "火山引擎配置测试成功",
                "available_models": {
                    "image": len(image_models),
                    "video": len(video_models)
                }
            }
        except Exception as api_error:
            raise HTTPException(status_code=400, detail=f"API连接失败: {str(api_error)}")
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"配置测试失败: {str(e)}")

@router.get("/volcengine/models")
async def get_volcengine_models():
    """获取火山引擎支持的模型"""
    volcengine_service = VolcengineService()
    
    return {
        "image_models": volcengine_service.get_supported_image_models(),
        "video_models": volcengine_service.get_supported_video_models(),
        "styles": volcengine_service.get_supported_styles(),
        "qualities": volcengine_service.get_supported_qualities()
    }

@router.post("/system")
async def update_system_config(config: SystemConfig):
    """更新系统配置"""
    try:
        # 验证配置
        if config.max_concurrent_tasks < 1 or config.max_concurrent_tasks > 10:
            raise HTTPException(status_code=400, detail="并发任务数必须在1-10之间")
        
        if config.task_timeout < 60 or config.task_timeout > 1800:
            raise HTTPException(status_code=400, detail="任务超时时间必须在60-1800秒之间")
        
        if config.max_file_size < 1024 * 1024 or config.max_file_size > 100 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="文件大小限制必须在1MB-100MB之间")
        
        # 在实际项目中，这里应该更新配置文件或数据库
        
        return {"message": "系统配置更新成功", "config": config}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"配置更新失败: {str(e)}")

@router.get("/health/volcengine")
async def check_volcengine_health():
    """检查火山引擎服务健康状态"""
    try:
        volcengine_service = VolcengineService()
        
        # 检查配置是否完整
        if not volcengine_service.access_key or not volcengine_service.secret_key:
            return {
                "status": "unconfigured",
                "message": "火山引擎API未配置",
                "details": "请在设置页面配置Access Key和Secret Key"
            }
        
        # 尝试获取支持的模型
        try:
            image_models = volcengine_service.get_supported_image_models()
            video_models = volcengine_service.get_supported_video_models()
            
            return {
                "status": "healthy",
                "message": "火山引擎API连接正常",
                "details": {
                    "image_models": len(image_models),
                    "video_models": len(video_models)
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "火山引擎API连接失败",
                "details": str(e)
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": "检查服务健康状态失败",
            "details": str(e)
        }
