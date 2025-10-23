"""
自定义打印服务模块
"""

from typing import Optional, Dict, Any, List
from ..models.order import PrintOrder
from ..models.response import PrintResponse, APIResponse
from ..utils.config import Config
from ..utils.network import NetworkClient, ResponseHandler
from ..utils.exceptions import ValidationError


class PrintingService:
    """自定义打印服务类"""
    
    def __init__(self, config: Config):
        self.config = config
        self.client = NetworkClient(config)
        self.base_url = config.base_url
    
    def print_template(self, order: PrintOrder) -> PrintResponse:
        """
        自定义模板打印
        
        Args:
            order: 打印订单信息
            
        Returns:
            PrintResponse: 打印响应
            
        Raises:
            ValidationError: 数据验证错误
            APIError: API调用错误
        """
        # 验证订单数据
        order.validate()
        
        # 构建请求URL
        url = f"{self.base_url}/print"
        
        # 准备请求数据
        request_data = order.to_dict()
        
        # 发送请求
        response_data = self.client.make_request(url, request_data)
        response_data = ResponseHandler.handle_response(response_data)
        
        return PrintResponse.from_dict(response_data)
    
    def print_simple(self, temp_id: str, content: Dict[str, Any], 
                    **kwargs) -> PrintResponse:
        """
        简化的打印接口
        
        Args:
            temp_id: 模板ID
            content: 打印内容
            **kwargs: 其他可选参数
            
        Returns:
            PrintResponse: 打印响应
        """
        order = PrintOrder(
            temp_id=temp_id,
            content=content,
            **kwargs
        )
        
        return self.print_template(order)
    
    def reprint_template(self, task_id: str) -> PrintResponse:
        """
        重新打印模板
        
        Args:
            task_id: 任务ID
            
        Returns:
            PrintResponse: 重打响应
        """
        url = f"{self.base_url}/reprint"
        
        request_data = {
            "taskId": task_id
        }
        
        response_data = self.client.make_request(url, request_data)
        response_data = ResponseHandler.handle_response(response_data)
        
        return PrintResponse.from_dict(response_data)
    
    def query_device_status(self, device_id: str) -> APIResponse:
        """
        查询打印设备状态
        
        Args:
            device_id: 设备ID
            
        Returns:
            APIResponse: 设备状态响应
        """
        url = f"{self.base_url}/device/status"
        
        request_data = {
            "deviceId": device_id
        }
        
        response_data = self.client.make_request(url, request_data, method="GET")
        response_data = ResponseHandler.handle_response(response_data)
        
        return APIResponse.from_dict(response_data)
    
    def get_print_templates(self) -> List[Dict[str, Any]]:
        """
        获取可用的打印模板列表
        
        Returns:
            List[Dict[str, Any]]: 模板列表
        """
        # 常用打印模板
        templates = [
            {
                "id": "express_waybill",
                "name": "快递面单",
                "description": "标准快递面单模板",
                "size": "100x150mm",
                "type": "waybill"
            },
            {
                "id": "thermal_label", 
                "name": "热敏标签",
                "description": "通用热敏标签打印",
                "size": "40x30mm",
                "type": "label"
            },
            {
                "id": "receipt",
                "name": "收据模板",
                "description": "通用收据打印模板",
                "size": "80x120mm", 
                "type": "receipt"
            },
            {
                "id": "invoice",
                "name": "发票模板",
                "description": "标准发票打印模板",
                "size": "210x148mm",
                "type": "invoice"
            }
        ]
        
        return templates
    
    def create_waybill_print_content(
        self,
        sender_name: str,
        sender_phone: str,
        sender_address: str,
        receiver_name: str,
        receiver_phone: str,
        receiver_address: str,
        cargo: str,
        waybill_number: str = "",
        **kwargs
    ) -> Dict[str, Any]:
        """
        创建快递面单打印内容
        
        Args:
            sender_name: 寄件人姓名
            sender_phone: 寄件人电话
            sender_address: 寄件人地址
            receiver_name: 收件人姓名
            receiver_phone: 收件人电话
            receiver_address: 收件人地址
            cargo: 货物名称
            waybill_number: 快递单号
            **kwargs: 其他字段
            
        Returns:
            Dict[str, Any]: 打印内容
        """
        content = {
            "senderName": sender_name,
            "senderPhone": sender_phone,
            "senderAddress": sender_address,
            "receiverName": receiver_name,
            "receiverPhone": receiver_phone,
            "receiverAddress": receiver_address,
            "cargo": cargo,
            "waybillNumber": waybill_number,
            "date": kwargs.get("date", ""),
            "weight": kwargs.get("weight", ""),
            "price": kwargs.get("price", ""),
            "remark": kwargs.get("remark", "")
        }
        
        # 添加其他可选字段
        content.update(kwargs)
        
        return content
    
    def batch_print(self, orders: List[PrintOrder]) -> List[PrintResponse]:
        """
        批量打印
        
        Args:
            orders: 打印订单列表
            
        Returns:
            List[PrintResponse]: 批量打印结果
        """
        results = []
        
        for order in orders:
            try:
                result = self.print_template(order)
                results.append(result)
            except Exception as e:
                # 创建失败的响应
                error_response = PrintResponse(
                    success=False,
                    message=str(e),
                    code="BATCH_ERROR"
                )
                results.append(error_response)
        
        return results
    
    def validate_template_content(self, temp_id: str, 
                                content: Dict[str, Any]) -> bool:
        """
        验证模板内容格式
        
        Args:
            temp_id: 模板ID
            content: 打印内容
            
        Returns:
            bool: 是否有效
        """
        if not content:
            return False
        
        # 根据模板类型进行不同的验证
        if temp_id == "express_waybill":
            required_fields = [
                "senderName", "senderPhone", "senderAddress",
                "receiverName", "receiverPhone", "receiverAddress", 
                "cargo"
            ]
            
            for field in required_fields:
                if field not in content or not content[field]:
                    return False
        
        return True
    
    def generate_print_preview(self, temp_id: str, 
                             content: Dict[str, Any]) -> str:
        """
        生成打印预览（文本格式）
        
        Args:
            temp_id: 模板ID
            content: 打印内容
            
        Returns:
            str: 预览文本
        """
        if temp_id == "express_waybill":
            preview = f"""
┌──────────────────────────────────────────────────────┐
│                    📦 快递面单                       │
├──────────────────────────────────────────────────────┤
│  运单号码: {content.get('waybillNumber', 'N/A'):<30}    │
├──────────────────────────────────────────────────────┤
│  📤 寄件信息:                                        │
│     {content.get('senderName', ''):<30}              │
│     📞 {content.get('senderPhone', ''):<20}          │
│     📍 {content.get('senderAddress', ''):<30}        │
├──────────────────────────────────────────────────────┤
│  📥 收件信息:                                        │
│     {content.get('receiverName', ''):<30}            │
│     📞 {content.get('receiverPhone', ''):<20}        │
│     📍 {content.get('receiverAddress', ''):<30}      │
├──────────────────────────────────────────────────────┤
│  📦 物品: {content.get('cargo', ''):<20} 重量: {content.get('weight', 'N/A'):<10} │
│  💰 费用: ¥{content.get('price', '0.00'):<10} 备注: {content.get('remark', ''):<15} │
│  📅 日期: {content.get('date', ''):<30}              │
└──────────────────────────────────────────────────────┘
            """
        else:
            # 通用预览格式
            preview = "打印内容:\n"
            for key, value in content.items():
                preview += f"{key}: {value}\n"
        
        return preview.strip()
    
    def close(self):
        """关闭服务"""
        self.client.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()