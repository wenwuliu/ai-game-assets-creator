from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base

class Sprite(Base):
    """精灵图模型"""
    __tablename__ = "sprites"
    
    id = Column(Integer, primary_key=True, index=True)
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False)
    action_type = Column(String(50), nullable=False, comment="动作类型")
    frame_count = Column(Integer, default=10, comment="帧数")
    
    # 文件路径
    video_path = Column(String(500), comment="生成的视频路径")
    frames_path = Column(String(500), comment="提取的帧路径")
    sprite_sheet_path = Column(String(500), comment="精灵图路径")
    
    # 状态和配置
    status = Column(String(20), default="pending", comment="生成状态")
    progress = Column(Integer, default=0, comment="生成进度")
    error_message = Column(Text, comment="错误信息")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    character = relationship("Character", back_populates="sprites")
    
    def __repr__(self):
        return f"<Sprite(character_id={self.character_id}, action_type='{self.action_type}')>"
