from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class Character(Base):
    """角色模型"""
    __tablename__ = "characters"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="角色名称")
    description = Column(Text, comment="角色描述")
    style = Column(String(100), comment="角色风格")
    prompt = Column(Text, comment="生成提示词")
    status = Column(String(20), default="pending", comment="生成状态")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 文件路径
    portrait_path = Column(String(500), comment="立绘文件路径")
    sprite_sheet_path = Column(String(500), comment="精灵图文件路径")
    
    # 配置信息
    frame_count = Column(Integer, default=10, comment="动作帧数")
    frame_width = Column(Integer, comment="帧宽度")
    frame_height = Column(Integer, comment="帧高度")
    
    # 关联关系
    sprites = relationship("Sprite", back_populates="character")
    
    def __repr__(self):
        return f"<Character(name='{self.name}', style='{self.style}')>"
