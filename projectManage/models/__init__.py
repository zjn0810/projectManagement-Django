# projectManage/models/__init__.py

from .base import BaseModel
from .project import Project
from .server import ServerAsset
from .repair import RepairRecord
from .user_preference import UserPreference  # 添加这行

__all__ = [
    'BaseModel', 
    'Project', 
    'ServerAsset', 
    'RepairRecord',
    'UserPreference',  # 添加这行
]
