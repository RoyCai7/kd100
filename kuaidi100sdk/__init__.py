"""
快递100 Python SDK
工业级快递电子面单和自定义打印解决方案

版本: 1.0.0
作者: 快递100团队
许可: MIT License
"""

from .core.client import Kuaidi100Client
from .core.waybill import WaybillService
from .core.printing import PrintingService
from .models.person import PersonInfo
from .models.order import OrderInfo, WaybillOrder
from .models.response import APIResponse, WaybillResponse, PrintResponse
from .utils.exceptions import (
    Kuaidi100Exception,
    AuthenticationError,
    ValidationError,
    NetworkError,
    APIError
)
from .utils.config import Config

# SDK版本信息
__version__ = "1.0.0"
__author__ = "快递100团队"
__email__ = "support@kuaidi100.com"
__url__ = "https://api.kuaidi100.com"

# 公开的API接口
__all__ = [
    # 核心客户端
    "Kuaidi100Client",
    
    # 服务类
    "WaybillService",
    "PrintingService",
    
    # 数据模型
    "PersonInfo",
    "OrderInfo", 
    "WaybillOrder",
    
    # 响应模型
    "APIResponse",
    "WaybillResponse",
    "PrintResponse",
    
    # 异常类
    "Kuaidi100Exception",
    "AuthenticationError",
    "ValidationError", 
    "NetworkError",
    "APIError",
    
    # 配置
    "Config",
    
    # 版本信息
    "__version__",
    "__author__",
    "__email__",
    "__url__"
]

# 默认配置
DEFAULT_CONFIG = {
    "base_url": "https://poll.kuaidi100.com",
    "timeout": 30,
    "retry_count": 3,
    "retry_delay": 1.0,
    "debug": False
}

def create_client(key: str, secret: str, **kwargs) -> Kuaidi100Client:
    """
    快速创建Kuaidi100客户端实例
    
    Args:
        key: 快递100分配的KEY
        secret: 快递100分配的SECRET
        **kwargs: 其他配置参数
        
    Returns:
        Kuaidi100Client: 配置好的客户端实例
        
    Example:
        >>> client = kuaidi100sdk.create_client("your_key", "your_secret")
        >>> waybill = client.create_waybill(...)
    """
    config = Config(key=key, secret=secret, **kwargs)
    return Kuaidi100Client(config)

# 便捷的全局实例（可选）
_default_client = None

def set_default_client(client: Kuaidi100Client) -> None:
    """设置默认的全局客户端实例"""
    global _default_client
    _default_client = client

def get_default_client() -> Kuaidi100Client:
    """获取默认的全局客户端实例"""
    if _default_client is None:
        raise Kuaidi100Exception(
            "默认客户端未设置，请先调用 set_default_client() 或创建客户端实例"
        )
    return _default_client

# SDK信息展示
def info():
    """显示SDK信息"""
    print(f"""
快递100 Python SDK v{__version__}
================================
📦 功能特性:
  • 电子面单创建和管理
  • 自定义模板打印
  • 物流跟踪和订阅
  • 完整的错误处理
  • 工业级稳定性

🔗 快速开始:
  from kuaidi100sdk import create_client
  client = create_client("your_key", "your_secret")

📚 文档: {__url__}
💬 支持: {__email__}
""")

if __name__ == "__main__":
    info()