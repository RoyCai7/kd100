"""
API响应数据模型
"""

from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass
from datetime import datetime


@dataclass
class APIResponse:
    """API基础响应类"""
    
    success: bool
    message: str
    code: Optional[Union[str, int]] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    @classmethod
    def from_dict(cls, response_data: Dict[str, Any]) -> 'APIResponse':
        """从API响应字典创建实例"""
        return cls(
            success=response_data.get("success", response_data.get("result", False)),
            message=response_data.get("message", ""),
            code=response_data.get("code", response_data.get("returnCode")),
            data=response_data.get("data")
        )
    
    def is_success(self) -> bool:
        """判断是否成功"""
        return self.success
    
    def raise_for_error(self) -> None:
        """如果有错误则抛出异常"""
        if not self.success:
            from ..utils.exceptions import handle_api_error
            handle_api_error({
                "success": self.success,
                "message": self.message,
                "code": self.code,
                "data": self.data
            })
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "success": self.success,
            "message": self.message,
            "code": self.code,
            "data": self.data,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


@dataclass
class WaybillResponse(APIResponse):
    """电子面单响应类"""
    
    def get_waybill_number(self) -> Optional[str]:
        """获取快递单号"""
        if self.data:
            return self.data.get("kuaidinum")
        return None
    
    def get_task_id(self) -> Optional[str]:
        """获取任务ID"""
        if self.data:
            return self.data.get("taskId")
        return None
    
    def get_order_id(self) -> Optional[str]:
        """获取订单ID"""
        if self.data:
            return self.data.get("orderId")
        return None
    
    def get_print_data(self) -> Optional[str]:
        """获取打印数据（图片base64或HTML）"""
        if self.data:
            return self.data.get("printData")
        return None
    
    def get_price(self) -> Optional[float]:
        """获取运费"""
        if self.data:
            price = self.data.get("price")
            return float(price) if price else None
        return None
    
    def get_status(self) -> Optional[str]:
        """获取订单状态"""
        if self.data:
            return self.data.get("status")
        return None
    
    def get_courier_code(self) -> Optional[str]:
        """获取快递公司编码"""
        if self.data:
            return self.data.get("kuaidicom")
        return None
    
    def to_waybill_info(self) -> Dict[str, Any]:
        """转换为面单信息字典"""
        return {
            "waybill_number": self.get_waybill_number(),
            "task_id": self.get_task_id(),
            "order_id": self.get_order_id(),
            "courier_code": self.get_courier_code(),
            "price": self.get_price(),
            "status": self.get_status(),
            "print_data": self.get_print_data(),
            "created_at": self.timestamp
        }


@dataclass
class PrintResponse(APIResponse):
    """自定义打印响应类"""
    
    def get_print_url(self) -> Optional[str]:
        """获取打印URL"""
        if self.data:
            return self.data.get("printUrl")
        return None
    
    def get_task_id(self) -> Optional[str]:
        """获取任务ID"""
        if self.data:
            return self.data.get("taskId")
        return None
    
    def get_device_id(self) -> Optional[str]:
        """获取设备ID"""
        if self.data:
            return self.data.get("deviceId")
        return None
    
    def get_print_status(self) -> Optional[str]:
        """获取打印状态"""
        if self.data:
            return self.data.get("status")
        return None


@dataclass 
class TrackingResponse(APIResponse):
    """物流跟踪响应类"""
    
    def get_tracking_info(self) -> List[Dict[str, Any]]:
        """获取跟踪信息列表"""
        if self.data and "data" in self.data:
            return self.data["data"]
        return []
    
    def get_latest_status(self) -> Optional[Dict[str, Any]]:
        """获取最新状态"""
        tracking_info = self.get_tracking_info()
        return tracking_info[0] if tracking_info else None
    
    def get_waybill_number(self) -> Optional[str]:
        """获取快递单号"""
        if self.data:
            return self.data.get("nu")
        return None
    
    def get_courier_code(self) -> Optional[str]:
        """获取快递公司编码"""
        if self.data:
            return self.data.get("com")
        return None
    
    def get_delivery_status(self) -> Optional[str]:
        """获取配送状态"""
        if self.data:
            return self.data.get("state")
        return None
    
    def is_delivered(self) -> bool:
        """判断是否已签收"""
        status = self.get_delivery_status()
        return status == "3"  # 3表示已签收


@dataclass
class SubscribeResponse(APIResponse):
    """订阅响应类"""
    
    def get_subscription_id(self) -> Optional[str]:
        """获取订阅ID"""
        if self.data:
            return self.data.get("subscriptionId")
        return None
    
    def is_subscribed(self) -> bool:
        """判断是否订阅成功"""
        return self.success and self.get_subscription_id() is not None


@dataclass
class BatchResponse:
    """批量操作响应类"""
    
    total: int
    success_count: int
    failed_count: int
    results: List[APIResponse]
    
    @property
    def success_rate(self) -> float:
        """成功率"""
        return self.success_count / self.total if self.total > 0 else 0.0
    
    def get_failed_results(self) -> List[APIResponse]:
        """获取失败的结果"""
        return [result for result in self.results if not result.success]
    
    def get_success_results(self) -> List[APIResponse]:
        """获取成功的结果"""
        return [result for result in self.results if result.success]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "total": self.total,
            "success_count": self.success_count,
            "failed_count": self.failed_count,
            "success_rate": self.success_rate,
            "results": [result.to_dict() for result in self.results]
        }