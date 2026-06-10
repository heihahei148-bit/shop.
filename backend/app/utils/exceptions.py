
"""
自定义业务异常模块

定义应用专属的业务异常类，用于统一处理业务逻辑中的异常情况。
"""


class AppException(Exception):
    """
    自定义业务异常类
    
    用于封装业务逻辑中的异常，包含错误消息和错误码。
    由全局异常处理器统一捕获并返回标准化响应。
    
    Attributes:
        message: 错误提示信息
        code: 错误码，用于前端判断错误类型
    """

    def __init__(self, message: str = "业务异常", code: int = 400):
        """
        初始化异常
        
        Args:
            message: 错误消息，默认为"业务异常"
            code: 错误码，默认为400（请求错误）
        """
        self.message = message
        self.code = code
        super().__init__(message)