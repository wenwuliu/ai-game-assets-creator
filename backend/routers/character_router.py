from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.character import Character
from models.sprite import Sprite

router = APIRouter()

# Pydantic模型
class CharacterCreate(BaseModel):
    name: str
    description: Optional[str] = None
    style: Optional[str] = None
    prompt: Optional[str] = None
    frame_count: int = 10

class CharacterResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    style: Optional[str]
    prompt: Optional[str]
    status: str
    frame_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/", response_model=CharacterResponse)
async def create_character(
    character: CharacterCreate,
    db: Session = Depends(get_db)
):
    """创建新角色"""
    db_character = Character(
        name=character.name,
        description=character.description,
        style=character.style,
        prompt=character.prompt,
        frame_count=character.frame_count
    )
    
    db.add(db_character)
    db.commit()
    db.refresh(db_character)
    
    return db_character

@router.get("/", response_model=List[CharacterResponse])
async def get_characters(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取角色列表"""
    characters = db.query(Character).offset(skip).limit(limit).all()
    return characters

@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: int,
    db: Session = Depends(get_db)
):
    """获取单个角色"""
    character = db.query(Character).filter(Character.id == character_id).first()
    if not character:
        raise HTTPException(status_code=404, detail="角色不存在")
    return character

@router.put("/{character_id}", response_model=CharacterResponse)
async def update_character(
    character_id: int,
    character: CharacterCreate,
    db: Session = Depends(get_db)
):
    """更新角色信息"""
    db_character = db.query(Character).filter(Character.id == character_id).first()
    if not db_character:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    for field, value in character.dict().items():
        setattr(db_character, field, value)
    
    db.commit()
    db.refresh(db_character)
    return db_character

@router.delete("/{character_id}")
async def delete_character(
    character_id: int,
    db: Session = Depends(get_db)
):
    """删除角色"""
    character = db.query(Character).filter(Character.id == character_id).first()
    if not character:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    db.delete(character)
    db.commit()
    
    return {"message": "角色删除成功"}
