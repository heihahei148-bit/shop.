"""
统一响应格式工具模块

提供标准化的API响应格式，确保前后端数据交互一致性。
"""
from typing import Any


def success(data: Any = None, message: str = "success") -> dict:
    """
    成功响应格式
    
    Args:
        data: 返回的数据内容
        message: 提示信息，默认为"success"
    
    Returns:
        dict: 包含code、message、data的响应字典
    """
    return {
        "code": 0,
        "message": message,
        "data": data
    }


def fail(message: str = "error", code: int = 400, data: Any = None) -> dict:
    """
    失败响应格式
    
    Args:
        message: 错误提示信息，默认为"error"
        code: 错误码，默认为400
        data: 附加数据（可选）
    
    Returns:
        dict: 包含code、message、data的响应字典
    """
    return {
        "code": code,
        "message": message,
        "data": data
    }
