"""
电子面单服务模块
"""

from typing import Optional, Dict, Any, List
from ..models.order import WaybillOrder
from ..models.person import PersonInfo
from ..models.response import WaybillResponse, SubscribeResponse, APIResponse
from ..utils.config import Config
from ..utils.network import NetworkClient, ResponseHandler
from ..utils.exceptions import ValidationError, TemplateNotFoundError


class WaybillService:
    """电子面单服务类"""
    
    def __init__(self, config: Config):
        self.config = config
        self.client = NetworkClient(config)
        self.base_url = config.base_url
    
    def create_order(self, order: WaybillOrder) -> WaybillResponse:
        """
        创建电子面单订单
        
        Args:
            order: 面单订单信息
            
        Returns:
            WaybillResponse: 面单创建响应
            
        Raises:
            ValidationError: 数据验证错误
            TemplateNotFoundError: 模板未找到
            APIError: API调用错误
        """
        # 验证订单数据
        order.validate()
        
        # 检查模板ID
        if not order.temp_id:
            template_id = self.config.get_template_id(order.kuaidicom)
            if not template_id:
                raise TemplateNotFoundError(
                    f"快递公司 {order.kuaidicom} 的模板ID未配置"
                )
            order.temp_id = template_id
        
        # 构建请求URL
        url = f"{self.base_url}/order"
        
        # 准备请求数据
        request_data = order.to_dict()
        
        # 发送请求
        response_data = self.client.make_request(url, request_data)
        response_data = ResponseHandler.handle_response(response_data)
        
        return WaybillResponse.from_dict(response_data)
    
    def create_simple_order(
        self,
        kuaidicom: str,
        send_man: PersonInfo,
        rec_man: PersonInfo,
        cargo: str,
        **kwargs
    ) -> WaybillResponse:
        """
        简化的面单创建接口
        
        Args:
            kuaidicom: 快递公司编码
            send_man: 寄件人信息
            rec_man: 收件人信息
            cargo: 货物名称
            **kwargs: 其他可选参数
            
        Returns:
            WaybillResponse: 面单创建响应
        """
        order = WaybillOrder(
            kuaidicom=kuaidicom,
            send_man=send_man,
            rec_man=rec_man,
            cargo=cargo,
            **kwargs
        )
        
        return self.create_order(order)
    
    def cancel_order(self, waybill_number: str, kuaidicom: str, 
                    cancel_msg: str = "用户取消") -> APIResponse:
        """
        取消电子面单订单
        
        Args:
            waybill_number: 快递单号
            kuaidicom: 快递公司编码
            cancel_msg: 取消原因
            
        Returns:
            APIResponse: 取消结果
        """
        url = f"{self.base_url}/cancel"
        
        request_data = {
            "kuaidicom": kuaidicom,
            "kuaidinum": waybill_number,
            "cancelMsg": cancel_msg
        }
        
        response_data = self.client.make_request(url, request_data)
        response_data = ResponseHandler.handle_response(response_data)
        
        return APIResponse.from_dict(response_data)
    
    def reprint_order(self, waybill_number: str, kuaidicom: str,
                     print_type: str = "IMAGE") -> WaybillResponse:
        """
        重新打印电子面单
        
        Args:
            waybill_number: 快递单号
            kuaidicom: 快递公司编码
            print_type: 打印类型
            
        Returns:
            WaybillResponse: 重打响应
        """
        url = f"{self.base_url}/reprint"
        
        request_data = {
            "kuaidicom": kuaidicom,
            "kuaidinum": waybill_number,
            "printType": print_type
        }
        
        response_data = self.client.make_request(url, request_data)
        response_data = ResponseHandler.handle_response(response_data)
        
        return WaybillResponse.from_dict(response_data)
    
    def subscribe_tracking(self, waybill_number: str, kuaidicom: str,
                          callback_url: Optional[str] = None) -> SubscribeResponse:
        """
        订阅物流跟踪
        
        Args:
            waybill_number: 快递单号
            kuaidicom: 快递公司编码  
            callback_url: 回调地址
            
        Returns:
            SubscribeResponse: 订阅响应
        """
        url = f"{self.base_url}/subscribe"
        
        request_data = {
            "company": kuaidicom,
            "number": waybill_number,
            "from": "",
            "to": "",
            "key": self.config.key,
            "parameters": {
                "callbackurl": callback_url or "",
                "salt": "",
                "resultv2": "1"
            }
        }
        
        response_data = self.client.make_request(url, request_data)
        response_data = ResponseHandler.handle_response(response_data)
        
        return SubscribeResponse.from_dict(response_data)
    
    def batch_create_orders(self, orders: List[WaybillOrder]) -> List[WaybillResponse]:
        """
        批量创建面单订单
        
        Args:
            orders: 订单列表
            
        Returns:
            List[WaybillResponse]: 批量创建结果
        """
        results = []
        
        for order in orders:
            try:
                result = self.create_order(order)
                results.append(result)
            except Exception as e:
                # 创建失败的响应
                error_response = WaybillResponse(
                    success=False,
                    message=str(e),
                    code="BATCH_ERROR"
                )
                results.append(error_response)
        
        return results
    
    def get_supported_couriers(self) -> List[Dict[str, str]]:
        """
        获取支持的快递公司列表
        
        Returns:
            List[Dict[str, str]]: 快递公司信息列表
        """
        # 常用快递公司列表
        couriers = [
            {"code": "shunfeng", "name": "顺丰速运", "type": "全网型"},
            {"code": "zhongtong", "name": "中通快递", "type": "全网型"},
            {"code": "yuantong", "name": "圆通速递", "type": "全网型"},
            {"code": "shentong", "name": "申通快递", "type": "全网型"},
            {"code": "yunda", "name": "韵达速递", "type": "全网型"},
            {"code": "baishi", "name": "百世快递", "type": "全网型"},
            {"code": "jd", "name": "京东快递", "type": "电商快递"},
            {"code": "debangkuaidi", "name": "德邦快递", "type": "专业快递"},
            {"code": "ems", "name": "中国邮政", "type": "邮政快递"},
            {"code": "tiantian", "name": "天天快递", "type": "全网型"}
        ]
        
        return couriers
    
    def validate_address(self, address: str, city: str = "") -> bool:
        """
        验证地址格式（简单验证）
        
        Args:
            address: 地址
            city: 城市
            
        Returns:
            bool: 是否有效
        """
        if not address or len(address.strip()) < 5:
            return False
        
        # 简单的地址格式检查
        invalid_chars = ['<', '>', '{', '}', '[', ']']
        for char in invalid_chars:
            if char in address:
                return False
        
        return True
    
    def estimate_price(self, kuaidicom: str, weight: float, 
                      from_city: str, to_city: str) -> Optional[float]:
        """
        估算运费（简单估算）
        
        Args:
            kuaidicom: 快递公司编码
            weight: 重量(kg)
            from_city: 出发城市
            to_city: 目标城市
            
        Returns:
            Optional[float]: 预估价格
        """
        # 简单的价格估算逻辑
        base_prices = {
            "shunfeng": 15.0,
            "zhongtong": 8.0,
            "yuantong": 8.0,
            "shentong": 8.0,
            "yunda": 8.0,
            "baishi": 7.0,
            "jd": 12.0,
            "debangkuaidi": 10.0
        }
        
        base_price = base_prices.get(kuaidicom, 8.0)
        
        # 重量计费
        if weight > 1.0:
            additional_price = (weight - 1.0) * 2.0
            base_price += additional_price
        
        # 跨省加价
        if from_city != to_city:
            base_price += 2.0
        
        return round(base_price, 2)
    
    def close(self):
        """关闭服务"""
        self.client.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()