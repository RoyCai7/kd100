"""
快递100 SDK 异常处理模块
提供完整的异常类体系
"""

from typing import Optional, Dict, Any


class Kuaidi100Exception(Exception):
    """快递100 SDK基础异常类"""
    
    def __init__(self, message: str, error_code: Optional[str] = None, 
                 details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self) -> str:
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "details": self.details
        }


class AuthenticationError(Kuaidi100Exception):
    """认证错误"""
    
    def __init__(self, message: str = "认证失败", **kwargs):
        super().__init__(message, error_code="AUTH_ERROR", **kwargs)


class ValidationError(Kuaidi100Exception):
    """数据验证错误"""
    
    def __init__(self, message: str = "数据验证失败", field: Optional[str] = None, **kwargs):
        details = kwargs.get("details", {})
        if field:
            details["field"] = field
        kwargs["details"] = details
        super().__init__(message, error_code="VALIDATION_ERROR", **kwargs)


class NetworkError(Kuaidi100Exception):
    """网络连接错误"""
    
    def __init__(self, message: str = "网络连接失败", **kwargs):
        super().__init__(message, error_code="NETWORK_ERROR", **kwargs)


class APIError(Kuaidi100Exception):
    """API调用错误"""
    
    def __init__(self, message: str, api_code: Optional[str] = None, 
                 status_code: Optional[int] = None, **kwargs):
        details = kwargs.get("details", {})
        if api_code:
            details["api_code"] = api_code
        if status_code:
            details["status_code"] = status_code
        kwargs["details"] = details
        super().__init__(message, error_code="API_ERROR", **kwargs)


class TemplateNotFoundError(Kuaidi100Exception):
    """模板未找到错误"""
    
    def __init__(self, template_id: str, **kwargs):
        message = f"模板ID {template_id} 未找到或未配置"
        super().__init__(message, error_code="TEMPLATE_NOT_FOUND", **kwargs)


class InsufficientBalanceError(Kuaidi100Exception):
    """余额不足错误"""
    
    def __init__(self, message: str = "账户余额不足", **kwargs):
        super().__init__(message, error_code="INSUFFICIENT_BALANCE", **kwargs)


class RateLimitError(Kuaidi100Exception):
    """请求频率限制错误"""
    
    def __init__(self, message: str = "请求频率超过限制", retry_after: Optional[int] = None, **kwargs):
        details = kwargs.get("details", {})
        if retry_after:
            details["retry_after"] = retry_after
        kwargs["details"] = details
        super().__init__(message, error_code="RATE_LIMIT", **kwargs)


class WaybillError(Kuaidi100Exception):
    """电子面单相关错误"""
    
    def __init__(self, message: str, waybill_number: Optional[str] = None, **kwargs):
        details = kwargs.get("details", {})
        if waybill_number:
            details["waybill_number"] = waybill_number
        kwargs["details"] = details
        super().__init__(message, error_code="WAYBILL_ERROR", **kwargs)


class PrintError(Kuaidi100Exception):
    """打印相关错误"""
    
    def __init__(self, message: str, template_id: Optional[str] = None, **kwargs):
        details = kwargs.get("details", {})
        if template_id:
            details["template_id"] = template_id
        kwargs["details"] = details
        super().__init__(message, error_code="PRINT_ERROR", **kwargs)


def handle_api_error(response_data: Dict[str, Any]) -> None:
    """
    根据API响应数据抛出相应的异常
    
    Args:
        response_data: API响应数据
        
    Raises:
        相应的异常类
    """
    if response_data.get("success", True):
        return
    
    message = response_data.get("message", "API调用失败")
    code = response_data.get("code")
    
    # 根据错误代码映射到具体异常
    error_mappings = {
        "30001": TemplateNotFoundError,
        "30002": ValidationError,
        "40001": AuthenticationError,
        "40003": InsufficientBalanceError,
        "50001": NetworkError,
        "50002": RateLimitError,
    }
    
    if code and str(code) in error_mappings:
        exception_class = error_mappings[str(code)]
        if exception_class == TemplateNotFoundError:
            raise exception_class("", details={"api_response": response_data})
        else:
            raise exception_class(message, details={"api_response": response_data})
    
    # 默认API错误
    raise APIError(message, api_code=str(code) if code else None, 
                  details={"api_response": response_data})