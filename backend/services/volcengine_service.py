import hashlib
import hmac
import json
import time
import requests
from typing import Dict, Any, Optional, List
from pathlib import Path
import base64
from core.config import settings
import logging

logger = logging.getLogger(__name__)

class VolcengineService:
    """火山引擎API服务"""
    
    def __init__(self):
        self.access_key = settings.VOLCENGINE_ACCESS_KEY
        self.secret_key = settings.VOLCENGINE_SECRET_KEY
        self.region = settings.VOLCENGINE_REGION
        self.image_api_url = settings.VOLCENGINE_IMAGE_API_URL
        self.video_api_url = settings.VOLCENGINE_VIDEO_API_URL
        
        if not self.access_key or not self.secret_key:
            logger.warning("火山引擎API密钥未配置")
    
    def _generate_signature(self, method: str, path: str, params: Dict[str, Any], 
                           headers: Dict[str, str], body: str = "") -> Dict[str, str]:
        """生成火山引擎API签名"""
        # 构建规范请求字符串
        canonical_request = method + "\n" + path + "\n"
        
        # 添加查询参数
        if params:
            sorted_params = sorted(params.items())
            canonical_request += "&".join([f"{k}={v}" for k, v in sorted_params])
        canonical_request += "\n"
        
        # 添加头部
        if headers:
            sorted_headers = sorted(headers.items())
            canonical_request += "\n".join([f"{k}:{v}" for k, v in sorted_headers])
        canonical_request += "\n\n"
        
        # 添加签名头部
        signed_headers = ";".join([k.lower() for k, v in sorted_headers])
        canonical_request += signed_headers + "\n"
        
        # 添加请求体哈希
        body_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()
        canonical_request += body_hash
        
        # 生成签名
        string_to_sign = "HMAC-SHA256\n" + str(int(time.time())) + "\n" + \
                        f"{self.region}/volcengine/request\n" + \
                        hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()
        
        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        # 构建授权头
        authorization = f"HMAC-SHA256 Credential={self.access_key}/{self.region}/volcengine/request, " \
                       f"SignedHeaders={signed_headers}, Signature={signature}"
        
        return {
            "Authorization": authorization,
            "X-Date": str(int(time.time())),
            "Content-Type": "application/json"
        }
    
    async def generate_image(self, prompt: str, style: str = "anime", 
                           width: int = 512, height: int = 512, 
                           quality: str = "standard") -> Dict[str, Any]:
        """生成图片"""
        try:
            if not self.access_key or not self.secret_key:
                raise ValueError("火山引擎API密钥未配置")
            
            # 构建请求参数
            params = {
                "Action": "CreateImageGenerationTask",
                "Version": "2023-08-01",
                "Region": self.region
            }
            
            # 构建请求体
            body = {
                "model": settings.VOLCENGINE_IMAGE_MODEL,
                "prompt": prompt,
                "style": style,
                "width": width,
                "height": height,
                "quality": quality,
                "num_images": 1
            }
            
            body_str = json.dumps(body)
            
            # 生成签名
            headers = self._generate_signature("POST", "/", params, {}, body_str)
            
            # 发送请求
            response = requests.post(
                f"{self.image_api_url}/",
                params=params,
                headers=headers,
                json=body,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"图片生成成功: {result}")
                return result
            else:
                logger.error(f"图片生成失败: {response.status_code} - {response.text}")
                raise Exception(f"图片生成失败: {response.status_code}")
                
        except Exception as e:
            logger.error(f"图片生成异常: {str(e)}")
            raise
    
    async def generate_video(self, prompt: str, style: str = "anime",
                           width: int = 512, height: int = 512,
                           duration: int = 3, fps: int = 8) -> Dict[str, Any]:
        """生成视频"""
        try:
            if not self.access_key or not self.secret_key:
                raise ValueError("火山引擎API密钥未配置")
            
            # 构建请求参数
            params = {
                "Action": "CreateVideoGenerationTask",
                "Version": "2023-08-01",
                "Region": self.region
            }
            
            # 构建请求体
            body = {
                "model": settings.VOLCENGINE_VIDEO_MODEL,
                "prompt": prompt,
                "style": style,
                "width": width,
                "height": height,
                "duration": duration,
                "fps": fps,
                "num_videos": 1
            }
            
            body_str = json.dumps(body)
            
            # 生成签名
            headers = self._generate_signature("POST", "/", params, {}, body_str)
            
            # 发送请求
            response = requests.post(
                f"{self.video_api_url}/",
                params=params,
                headers=headers,
                json=body,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"视频生成成功: {result}")
                return result
            else:
                logger.error(f"视频生成失败: {response.status_code} - {response.text}")
                raise Exception(f"视频生成失败: {response.status_code}")
                
        except Exception as e:
            logger.error(f"视频生成异常: {str(e)}")
            raise
    
    async def get_task_status(self, task_id: str, task_type: str = "image") -> Dict[str, Any]:
        """获取任务状态"""
        try:
            if not self.access_key or not self.secret_key:
                raise ValueError("火山引擎API密钥未配置")
            
            # 构建请求参数
            params = {
                "Action": "GetTaskStatus",
                "Version": "2023-08-01",
                "Region": self.region,
                "TaskId": task_id,
                "TaskType": task_type
            }
            
            # 生成签名
            headers = self._generate_signature("GET", "/", params, {})
            
            # 发送请求
            response = requests.get(
                f"{self.video_api_url if task_type == 'video' else self.image_api_url}/",
                params=params,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"获取任务状态成功: {result}")
                return result
            else:
                logger.error(f"获取任务状态失败: {response.status_code} - {response.text}")
                raise Exception(f"获取任务状态失败: {response.status_code}")
                
        except Exception as e:
            logger.error(f"获取任务状态异常: {str(e)}")
            raise
    
    def get_supported_image_models(self) -> List[Dict[str, str]]:
        """获取支持的图片生成模型"""
        return [
            {"value": "volcengine_image_generation_v1", "label": "火山引擎图片生成V1", "description": "通用图片生成模型"},
            {"value": "volcengine_image_generation_v2", "label": "火山引擎图片生成V2", "description": "高质量图片生成模型"},
            {"value": "volcengine_image_generation_anime", "label": "火山引擎动漫风格", "description": "动漫风格图片生成"},
            {"value": "volcengine_image_generation_realistic", "label": "火山引擎写实风格", "description": "写实风格图片生成"}
        ]
    
    def get_supported_video_models(self) -> List[Dict[str, str]]:
        """获取支持的视频生成模型"""
        return [
            {"value": "volcengine_video_generation_v1", "label": "火山引擎视频生成V1", "description": "通用视频生成模型"},
            {"value": "volcengine_video_generation_v2", "label": "火山引擎视频生成V2", "description": "高质量视频生成模型"},
            {"value": "volcengine_video_generation_anime", "label": "火山引擎动漫风格", "description": "动漫风格视频生成"},
            {"value": "volcengine_video_generation_realistic", "label": "火山引擎写实风格", "description": "写实风格视频生成"}
        ]
    
    def get_supported_styles(self) -> List[Dict[str, str]]:
        """获取支持的风格"""
        return [
            {"value": "anime", "label": "动漫风格", "description": "日式动漫风格"},
            {"value": "realistic", "label": "写实风格", "description": "真实照片风格"},
            {"value": "cartoon", "label": "卡通风格", "description": "欧美卡通风格"},
            {"value": "pixel", "label": "像素风格", "description": "复古像素风格"},
            {"value": "oil_painting", "label": "油画风格", "description": "古典油画风格"},
            {"value": "watercolor", "label": "水彩风格", "description": "水彩画风格"}
        ]
    
    def get_supported_qualities(self) -> List[Dict[str, str]]:
        """获取支持的图片质量"""
        return [
            {"value": "draft", "label": "草稿质量", "description": "快速生成，质量较低"},
            {"value": "standard", "label": "标准质量", "description": "平衡速度和质量"},
            {"value": "high", "label": "高质量", "description": "较慢生成，质量较高"},
            {"value": "ultra", "label": "超高质量", "description": "最慢生成，质量最高"}
        ]
