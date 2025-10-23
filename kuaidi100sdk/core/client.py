"""
快递100 SDK 主客户端类
提供统一的API接口
"""

import logging
from typing import Optional, Dict, Any, List
from ..utils.config import Config
from ..core.waybill import WaybillService
from ..core.printing import PrintingService
from ..models.person import PersonInfo
from ..models.order import WaybillOrder, PrintOrder
from ..models.response import WaybillResponse, PrintResponse, APIResponse
from ..utils.exceptions import Kuaidi100Exception


class Kuaidi100Client:
    """快递100 SDK主客户端类"""
    
    def __init__(self, config: Config):
        """
        初始化客户端
        
        Args:
            config: 配置对象
        """
        self.config = config
        self._setup_logging()
        
        # 初始化服务
        self.waybill = WaybillService(config)
        self.printing = PrintingService(config)
        
        self.logger.info(f"Kuaidi100Client initialized with key: {config.key[:8]}...")
    
    def _setup_logging(self):
        """设置日志"""
        self.logger = logging.getLogger("kuaidi100sdk")
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # 设置日志级别
        level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        self.logger.setLevel(level)
        
        # 文件日志
        if self.config.log_file:
            file_handler = logging.FileHandler(self.config.log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    # ========== 电子面单相关方法 ==========
    
    def create_waybill(
        self,
        kuaidicom: str,
        sender: PersonInfo,
        receiver: PersonInfo,
        cargo: str,
        **kwargs
    ) -> WaybillResponse:
        """
        创建电子面单
        
        Args:
            kuaidicom: 快递公司编码
            sender: 寄件人信息
            receiver: 收件人信息
            cargo: 货物名称
            **kwargs: 其他可选参数
            
        Returns:
            WaybillResponse: 面单创建响应
            
        Example:
            >>> sender = PersonInfo("张三", "13800138000", print_addr="北京市朝阳区...")
            >>> receiver = PersonInfo("李四", "13888888888", print_addr="上海市浦东区...")
            >>> response = client.create_waybill("zhongtong", sender, receiver, "电子产品")
            >>> print(f"快递单号: {response.get_waybill_number()}")
        """
        self.logger.info(f"Creating waybill for {kuaidicom}: {cargo}")
        
        try:
            response = self.waybill.create_simple_order(
                kuaidicom, sender, receiver, cargo, **kwargs
            )
            
            self.logger.info(f"Waybill created successfully: {response.get_waybill_number()}")
            return response
            
        except Exception as e:
            self.logger.error(f"Failed to create waybill: {str(e)}")
            raise
    
    def create_waybill_order(self, order: WaybillOrder) -> WaybillResponse:
        """
        创建电子面单订单（完整参数）
        
        Args:
            order: 面单订单对象
            
        Returns:
            WaybillResponse: 面单创建响应
        """
        self.logger.info(f"Creating waybill order: {order}")
        
        try:
            response = self.waybill.create_order(order)
            self.logger.info(f"Waybill order created: {response.get_waybill_number()}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to create waybill order: {str(e)}")
            raise
    
    def cancel_waybill(self, waybill_number: str, kuaidicom: str,
                      cancel_msg: str = "用户取消") -> APIResponse:
        """
        取消电子面单
        
        Args:
            waybill_number: 快递单号
            kuaidicom: 快递公司编码
            cancel_msg: 取消原因
            
        Returns:
            APIResponse: 取消结果
        """
        self.logger.info(f"Cancelling waybill: {waybill_number}")
        
        try:
            response = self.waybill.cancel_order(waybill_number, kuaidicom, cancel_msg)
            self.logger.info(f"Waybill cancelled: {waybill_number}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to cancel waybill: {str(e)}")
            raise
    
    def reprint_waybill(self, waybill_number: str, kuaidicom: str,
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
        self.logger.info(f"Reprinting waybill: {waybill_number}")
        
        try:
            response = self.waybill.reprint_order(waybill_number, kuaidicom, print_type)
            self.logger.info(f"Waybill reprinted: {waybill_number}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to reprint waybill: {str(e)}")
            raise
    
    def subscribe_tracking(self, waybill_number: str, kuaidicom: str,
                          callback_url: Optional[str] = None) -> APIResponse:
        """
        订阅物流跟踪
        
        Args:
            waybill_number: 快递单号
            kuaidicom: 快递公司编码
            callback_url: 回调地址
            
        Returns:
            APIResponse: 订阅结果
        """
        self.logger.info(f"Subscribing tracking: {waybill_number}")
        
        try:
            response = self.waybill.subscribe_tracking(waybill_number, kuaidicom, callback_url)
            self.logger.info(f"Tracking subscribed: {waybill_number}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to subscribe tracking: {str(e)}")
            raise
    
    # ========== 自定义打印相关方法 ==========
    
    def print_template(self, temp_id: str, content: Dict[str, Any],
                      **kwargs) -> PrintResponse:
        """
        自定义模板打印
        
        Args:
            temp_id: 模板ID
            content: 打印内容
            **kwargs: 其他可选参数
            
        Returns:
            PrintResponse: 打印响应
            
        Example:
            >>> content = {
            ...     "title": "发货单",
            ...     "order_no": "20251023001",
            ...     "customer": "张三",
            ...     "items": ["商品A", "商品B"]
            ... }
            >>> response = client.print_template("receipt_template", content)
        """
        self.logger.info(f"Printing template: {temp_id}")
        
        try:
            response = self.printing.print_simple(temp_id, content, **kwargs)
            self.logger.info(f"Template printed: {temp_id}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to print template: {str(e)}")
            raise
    
    def print_waybill_label(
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
    ) -> PrintResponse:
        """
        打印快递面单标签
        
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
            PrintResponse: 打印响应
        """
        self.logger.info(f"Printing waybill label for: {waybill_number}")
        
        try:
            content = self.printing.create_waybill_print_content(
                sender_name, sender_phone, sender_address,
                receiver_name, receiver_phone, receiver_address,
                cargo, waybill_number, **kwargs
            )
            
            response = self.printing.print_simple("express_waybill", content)
            self.logger.info(f"Waybill label printed: {waybill_number}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to print waybill label: {str(e)}")
            raise
    
    def reprint_template(self, task_id: str) -> PrintResponse:
        """
        重新打印模板
        
        Args:
            task_id: 任务ID
            
        Returns:
            PrintResponse: 重打响应
        """
        self.logger.info(f"Reprinting template: {task_id}")
        
        try:
            response = self.printing.reprint_template(task_id)
            self.logger.info(f"Template reprinted: {task_id}")
            return response
        except Exception as e:
            self.logger.error(f"Failed to reprint template: {str(e)}")
            raise
    
    # ========== 批量操作方法 ==========
    
    def batch_create_waybills(self, orders: List[WaybillOrder]) -> List[WaybillResponse]:
        """
        批量创建电子面单
        
        Args:
            orders: 面单订单列表
            
        Returns:
            List[WaybillResponse]: 批量创建结果
        """
        self.logger.info(f"Batch creating {len(orders)} waybills")
        
        try:
            results = self.waybill.batch_create_orders(orders)
            success_count = sum(1 for r in results if r.success)
            self.logger.info(f"Batch waybill creation completed: {success_count}/{len(orders)} succeeded")
            return results
        except Exception as e:
            self.logger.error(f"Failed to batch create waybills: {str(e)}")
            raise
    
    def batch_print_templates(self, orders: List[PrintOrder]) -> List[PrintResponse]:
        """
        批量打印模板
        
        Args:
            orders: 打印订单列表
            
        Returns:
            List[PrintResponse]: 批量打印结果
        """
        self.logger.info(f"Batch printing {len(orders)} templates")
        
        try:
            results = self.printing.batch_print(orders)
            success_count = sum(1 for r in results if r.success)
            self.logger.info(f"Batch template printing completed: {success_count}/{len(orders)} succeeded")
            return results
        except Exception as e:
            self.logger.error(f"Failed to batch print templates: {str(e)}")
            raise
    
    # ========== 工具方法 ==========
    
    def get_supported_couriers(self) -> List[Dict[str, str]]:
        """
        获取支持的快递公司列表
        
        Returns:
            List[Dict[str, str]]: 快递公司信息
        """
        return self.waybill.get_supported_couriers()
    
    def get_print_templates(self) -> List[Dict[str, Any]]:
        """
        获取可用的打印模板
        
        Returns:
            List[Dict[str, Any]]: 模板列表
        """
        return self.printing.get_print_templates()
    
    def estimate_shipping_price(self, kuaidicom: str, weight: float,
                               from_city: str, to_city: str) -> Optional[float]:
        """
        估算运费
        
        Args:
            kuaidicom: 快递公司编码
            weight: 重量(kg)
            from_city: 出发城市
            to_city: 目标城市
            
        Returns:
            Optional[float]: 预估价格
        """
        return self.waybill.estimate_price(kuaidicom, weight, from_city, to_city)
    
    def validate_address(self, address: str, city: str = "") -> bool:
        """
        验证地址格式
        
        Args:
            address: 地址
            city: 城市
            
        Returns:
            bool: 是否有效
        """
        return self.waybill.validate_address(address, city)
    
    def preview_print(self, temp_id: str, content: Dict[str, Any]) -> str:
        """
        生成打印预览
        
        Args:
            temp_id: 模板ID
            content: 打印内容
            
        Returns:
            str: 预览文本
        """
        return self.printing.generate_print_preview(temp_id, content)
    
    # ========== 配置管理 ==========
    
    def update_config(self, **kwargs):
        """
        更新配置
        
        Args:
            **kwargs: 配置参数
        """
        self.config.update(**kwargs)
        self.logger.info("Configuration updated")
    
    def set_template_id(self, courier_code: str, template_id: str):
        """
        设置快递公司模板ID
        
        Args:
            courier_code: 快递公司编码
            template_id: 模板ID
        """
        self.config.set_template_id(courier_code, template_id)
        self.logger.info(f"Template ID set for {courier_code}: {template_id}")
    
    def get_config_info(self) -> Dict[str, Any]:
        """
        获取配置信息
        
        Returns:
            Dict[str, Any]: 配置信息
        """
        config_info = self.config.to_dict()
        # 隐藏敏感信息
        config_info["key"] = config_info["key"][:8] + "..." if config_info["key"] else ""
        config_info["secret"] = "***" if config_info["secret"] else ""
        return config_info
    
    # ========== 资源管理 ==========
    
    def close(self):
        """关闭客户端，释放资源"""
        self.waybill.close()
        self.printing.close()
        self.logger.info("Kuaidi100Client closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def __repr__(self) -> str:
        return f"Kuaidi100Client(key='{self.config.key[:8]}...', base_url='{self.config.base_url}')"