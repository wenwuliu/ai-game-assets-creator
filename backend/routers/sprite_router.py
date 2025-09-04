from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.character import Character
from models.sprite import Sprite
from services.sprite_service import SpriteService

router = APIRouter()

# Pydantic模型
class SpriteCreate(BaseModel):
    character_id: int
    action_type: str
    frame_count: int = 10

class SpriteResponse(BaseModel):
    id: int
    character_id: int
    action_type: str
    frame_count: int
    status: str
    progress: int
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/", response_model=SpriteResponse)
async def create_sprite(
    sprite: SpriteCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """创建精灵图生成任务"""
    # 检查角色是否存在
    character = db.query(Character).filter(Character.id == sprite.character_id).first()
    if not character:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    # 创建精灵图记录
    db_sprite = Sprite(
        character_id=sprite.character_id,
        action_type=sprite.action_type,
        frame_count=sprite.frame_count
    )
    
    db.add(db_sprite)
    db.commit()
    db.refresh(db_sprite)
    
    # 启动后台任务
    background_tasks.add_task(
        SpriteService.generate_sprite,
        sprite_id=db_sprite.id,
        db=db
    )
    
    return db_sprite

@router.get("/", response_model=List[SpriteResponse])
async def get_sprites(
    character_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取精灵图列表"""
    query = db.query(Sprite)
    
    if character_id:
        query = query.filter(Sprite.character_id == character_id)
    
    sprites = query.offset(skip).limit(limit).all()
    return sprites

@router.get("/{sprite_id}", response_model=SpriteResponse)
async def get_sprite(
    sprite_id: int,
    db: Session = Depends(get_db)
):
    """获取单个精灵图"""
    sprite = db.query(Sprite).filter(Sprite.id == sprite_id).first()
    if not sprite:
        raise HTTPException(status_code=404, detail="精灵图不存在")
    return sprite

@router.delete("/{sprite_id}")
async def delete_sprite(
    sprite_id: int,
    db: Session = Depends(get_db)
):
    """删除精灵图"""
    sprite = db.query(Sprite).filter(Sprite.id == sprite_id).first()
    if not sprite:
        raise HTTPException(status_code=404, detail="精灵图不存在")
    
    db.delete(sprite)
    db.commit()
    
    return {"message": "精灵图删除成功"}

@router.post("/{sprite_id}/regenerate")
async def regenerate_sprite(
    sprite_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """重新生成精灵图"""
    sprite = db.query(Sprite).filter(Sprite.id == sprite_id).first()
    if not sprite:
        raise HTTPException(status_code=404, detail="精灵图不存在")
    
    # 重置状态
    sprite.status = "pending"
    sprite.progress = 0
    sprite.error_message = None
    
    db.commit()
    
    # 启动后台任务
    background_tasks.add_task(
        SpriteService.generate_sprite,
        sprite_id=sprite_id,
        db=db
    )
    
    return {"message": "重新生成任务已启动"}
