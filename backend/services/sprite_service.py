import asyncio
import time
from sqlalchemy.orm import Session
from models.sprite import Sprite
from models.character import Character
from core.config import settings
from services.volcengine_service import VolcengineService
import os
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class SpriteService:
    """精灵图生成服务"""
    
    def __init__(self):
        self.volcengine_service = VolcengineService()
    
    @staticmethod
    async def generate_sprite(sprite_id: int, db: Session):
        """生成精灵图的主流程"""
        try:
            # 获取精灵图记录
            sprite = db.query(Sprite).filter(Sprite.id == sprite_id).first()
            if not sprite:
                return
            
            # 获取角色信息
            character = db.query(Character).filter(Character.id == sprite.character_id).first()
            if not character:
                sprite.status = "failed"
                sprite.error_message = "角色不存在"
                db.commit()
                return
            
            # 更新状态为处理中
            sprite.status = "processing"
            db.commit()
            
            # 使用火山引擎API生成视频
            await SpriteService._generate_with_volcengine(sprite, character, db)
            
        except Exception as e:
            # 处理错误
            sprite = db.query(Sprite).filter(Sprite.id == sprite_id).first()
            if sprite:
                sprite.status = "failed"
                sprite.error_message = str(e)
                db.commit()
            logger.error(f"生成精灵图失败: {str(e)}")
    
    @staticmethod
    async def _generate_with_volcengine(sprite: Sprite, character: Character, db: Session):
        """使用火山引擎API生成精灵图"""
        service = VolcengineService()
        
        try:
            # 构建提示词
            prompt = character.prompt or f"一个{character.style or '动漫'}风格的角色，{sprite.action_type}动作，{sprite.frame_count}帧动画"
            
            # 更新进度
            sprite.progress = 10
            db.commit()
            
            # 生成视频
            video_result = await service.generate_video(
                prompt=prompt,
                style=character.style or "anime",
                width=512,
                height=512,
                duration=3,
                fps=sprite.frame_count
            )
            
            sprite.progress = 30
            db.commit()
            
            # 检查视频生成结果
            if "TaskId" not in video_result:
                raise Exception("视频生成任务创建失败")
            
            task_id = video_result["TaskId"]
            logger.info(f"视频生成任务已创建: {task_id}")
            
            # 轮询任务状态
            max_attempts = 60  # 最多等待5分钟
            attempt = 0
            
            while attempt < max_attempts:
                await asyncio.sleep(5)  # 每5秒检查一次
                
                try:
                    status_result = await service.get_task_status(task_id, "video")
                    
                    if status_result.get("Status") == "Completed":
                        # 任务完成，获取结果
                        video_url = status_result.get("Result", {}).get("VideoUrl")
                        if video_url:
                            sprite.video_path = video_url
                            sprite.progress = 80
                            db.commit()
                            
                            # 模拟帧提取和精灵图合成（实际项目中需要真实的视频处理）
                            await SpriteService._process_video_frames(sprite, db)
                            break
                        else:
                            raise Exception("视频生成完成但未获取到URL")
                    
                    elif status_result.get("Status") == "Failed":
                        raise Exception(f"视频生成失败: {status_result.get('ErrorMessage', '未知错误')}")
                    
                    # 更新进度
                    progress = 30 + (attempt / max_attempts) * 50
                    sprite.progress = int(progress)
                    db.commit()
                    
                except Exception as e:
                    logger.warning(f"获取任务状态失败: {str(e)}")
                
                attempt += 1
            
            if attempt >= max_attempts:
                raise Exception("视频生成超时")
                
        except Exception as e:
            logger.error(f"火山引擎API调用失败: {str(e)}")
            raise
    
    @staticmethod
    async def _process_video_frames(sprite: Sprite, db: Session):
        """处理视频帧并生成精灵图"""
        try:
            # 模拟帧提取过程
            sprite.progress = 85
            db.commit()
            await asyncio.sleep(1)
            
            # 模拟背景去除
            sprite.progress = 90
            db.commit()
            await asyncio.sleep(1)
            
            # 模拟精灵图合成
            sprite.progress = 95
            db.commit()
            await asyncio.sleep(1)
            
            # 完成
            sprite.progress = 100
            sprite.status = "completed"
            
            # 生成模拟文件路径（实际项目中应该是真实的文件路径）
            sprite.frames_path = f"temp/frames_{sprite.id}/"
            sprite.sprite_sheet_path = f"outputs/sprite_{sprite.id}.png"
            
            db.commit()
            logger.info(f"精灵图生成完成: {sprite.id}")
            
        except Exception as e:
            logger.error(f"处理视频帧失败: {str(e)}")
            raise
    
    @staticmethod
    async def generate_character_portrait(character_id: int, db: Session) -> str:
        """生成角色立绘"""
        try:
            service = VolcengineService()
            
            # 获取角色信息
            character = db.query(Character).filter(Character.id == character_id).first()
            if not character:
                raise Exception("角色不存在")
            
            # 构建提示词
            prompt = character.prompt or f"一个{character.style or '动漫'}风格的角色立绘，正面视角，高清画质"
            
            # 生成图片
            result = await service.generate_image(
                prompt=prompt,
                style=character.style or "anime",
                width=1024,
                height=1024,
                quality="high"
            )
            
            # 检查结果
            if "TaskId" in result:
                task_id = result["TaskId"]
                
                # 轮询任务状态
                max_attempts = 30  # 最多等待2.5分钟
                attempt = 0
                
                while attempt < max_attempts:
                    await asyncio.sleep(5)
                    
                    try:
                        status_result = await service.get_task_status(task_id, "image")
                        
                        if status_result.get("Status") == "Completed":
                            image_url = status_result.get("Result", {}).get("ImageUrl")
                            if image_url:
                                # 更新角色立绘路径
                                character.portrait_path = image_url
                                db.commit()
                                return image_url
                            else:
                                raise Exception("图片生成完成但未获取到URL")
                        
                        elif status_result.get("Status") == "Failed":
                            raise Exception(f"图片生成失败: {status_result.get('ErrorMessage', '未知错误')}")
                    
                    except Exception as e:
                        logger.warning(f"获取图片任务状态失败: {str(e)}")
                    
                    attempt += 1
                
                raise Exception("图片生成超时")
            else:
                raise Exception("图片生成任务创建失败")
                
        except Exception as e:
            logger.error(f"生成角色立绘失败: {str(e)}")
            raise
    
    @staticmethod
    def get_supported_actions():
        """获取支持的动作类型"""
        return [
            "idle",      # 待机
            "walk",      # 走路
            "run",       # 跑步
            "jump",      # 跳跃
            "attack",    # 攻击
            "defend",    # 防御
            "cast",      # 施法
            "death"      # 死亡
        ]
    
    @staticmethod
    def get_default_frame_counts():
        """获取默认帧数配置"""
        return {
            "idle": 8,
            "walk": 10,
            "run": 12,
            "jump": 8,
            "attack": 6,
            "defend": 4,
            "cast": 8,
            "death": 6
        }
    
    @staticmethod
    def get_volcengine_service():
        """获取火山引擎服务实例"""
        return VolcengineService()
