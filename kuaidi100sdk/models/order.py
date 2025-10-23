"""
订单信息数据模型
"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from .person import PersonInfo


@dataclass
class OrderInfo:
    """基础订单信息类"""
    
    order_id: str
    cargo: str
    count: int = 1
    weight: Optional[float] = None
    remark: str = ""
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "orderId": self.order_id,
            "cargo": self.cargo,
            "count": self.count,
            "weight": self.weight,
            "remark": self.remark,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class WaybillOrder:
    """电子面单订单类"""
    
    # 基本信息
    kuaidicom: str  # 快递公司编码
    send_man: PersonInfo  # 寄件人
    rec_man: PersonInfo   # 收件人
    cargo: str            # 货物名称
    
    # 可选参数
    count: int = 1
    weight: Optional[float] = None
    order_id: str = ""
    
    # 服务配置
    pay_type: str = "SHIPPER"  # 付款方式：SHIPPER寄付, CONSIGNEE到付
    exp_type: str = "标准快递"   # 快递类型
    print_type: str = "IMAGE"   # 打印类型：IMAGE图片, HTML网页, CLOUD云打印, NON仅下单
    
    # 模板配置
    temp_id: str = ""           # 电子面单模板ID
    child_temp_id: str = ""     # 子模板ID
    back_temp_id: str = ""      # 回单模板ID
    
    # 增值服务
    valins_pay: Optional[float] = None  # 保价金额
    collection: Optional[float] = None  # 代收货款
    need_child: str = "0"      # 是否需要子单
    need_back: str = "0"       # 是否需要回单
    back_sign: int = 1         # 签回单类型
    
    # 其他参数
    remark: str = ""           # 备注
    partner_id: str = ""       # 合作伙伴ID
    partner_key: str = ""      # 合作伙伴密钥
    partner_secret: str = ""   # 合作伙伴密钥
    partner_name: str = ""     # 合作伙伴名称
    net: str = ""              # 网点代码
    code: str = ""             # 收件员代码
    check_man: str = ""        # 验证码
    
    # 元数据
    created_at: Optional[datetime] = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """初始化后验证"""
        self.validate()
    
    def validate(self) -> None:
        """验证订单数据的完整性"""
        from ..utils.exceptions import ValidationError
        
        if not self.kuaidicom:
            raise ValidationError("快递公司编码不能为空", field="kuaidicom")
        
        if not isinstance(self.send_man, PersonInfo):
            raise ValidationError("寄件人信息格式错误", field="send_man")
        
        if not isinstance(self.rec_man, PersonInfo):
            raise ValidationError("收件人信息格式错误", field="rec_man")
        
        if not self.cargo:
            raise ValidationError("货物名称不能为空", field="cargo")
        
        # 验证人员信息
        self.send_man.validate()
        self.rec_man.validate()
        
        # 验证付款方式
        valid_pay_types = ["SHIPPER", "CONSIGNEE"]
        if self.pay_type not in valid_pay_types:
            raise ValidationError(f"付款方式必须是 {valid_pay_types} 之一", field="pay_type")
        
        # 验证打印类型
        valid_print_types = ["IMAGE", "HTML", "CLOUD", "NON"]
        if self.print_type not in valid_print_types:
            raise ValidationError(f"打印类型必须是 {valid_print_types} 之一", field="print_type")
        
        # 验证重量
        if self.weight is not None and self.weight <= 0:
            raise ValidationError("重量必须大于0", field="weight")
        
        # 验证保价金额
        if self.valins_pay is not None and self.valins_pay <= 0:
            raise ValidationError("保价金额必须大于0", field="valins_pay")
        
        # 验证代收货款
        if self.collection is not None and self.collection <= 0:
            raise ValidationError("代收货款必须大于0", field="collection")
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为API请求格式的字典"""
        data = {
            "kuaidicom": self.kuaidicom,
            "sendMan": self.send_man.to_dict(),
            "recMan": self.rec_man.to_dict(),
            "cargo": self.cargo,
            "count": self.count,
            "payType": self.pay_type,
            "expType": self.exp_type,
            "printType": self.print_type,
            "tempId": self.temp_id,
            "needChild": self.need_child,
            "needBack": self.need_back,
            "backSign": self.back_sign,
            "remark": self.remark
        }
        
        # 添加可选字段
        if self.weight is not None:
            data["weight"] = self.weight
        if self.order_id:
            data["orderId"] = self.order_id
        if self.child_temp_id:
            data["childTempId"] = self.child_temp_id
        if self.back_temp_id:
            data["backTempId"] = self.back_temp_id
        if self.valins_pay is not None:
            data["valinsPay"] = self.valins_pay
        if self.collection is not None:
            data["collection"] = self.collection
        if self.partner_id:
            data["partnerId"] = self.partner_id
        if self.partner_key:
            data["partnerKey"] = self.partner_key
        if self.partner_secret:
            data["partnerSecret"] = self.partner_secret
        if self.partner_name:
            data["partnerName"] = self.partner_name
        if self.net:
            data["net"] = self.net
        if self.code:
            data["code"] = self.code
        if self.check_man:
            data["checkMan"] = self.check_man
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WaybillOrder':
        """从字典创建订单实例"""
        # 转换人员信息
        send_man = PersonInfo.from_dict(data.get("sendMan", {}))
        rec_man = PersonInfo.from_dict(data.get("recMan", {}))
        
        return cls(
            kuaidicom=data.get("kuaidicom", ""),
            send_man=send_man,
            rec_man=rec_man,
            cargo=data.get("cargo", ""),
            count=data.get("count", 1),
            weight=data.get("weight"),
            order_id=data.get("orderId", ""),
            pay_type=data.get("payType", "SHIPPER"),
            exp_type=data.get("expType", "标准快递"),
            print_type=data.get("printType", "IMAGE"),
            temp_id=data.get("tempId", ""),
            child_temp_id=data.get("childTempId", ""),
            back_temp_id=data.get("backTempId", ""),
            valins_pay=data.get("valinsPay"),
            collection=data.get("collection"),
            need_child=data.get("needChild", "0"),
            need_back=data.get("needBack", "0"),
            back_sign=data.get("backSign", 1),
            remark=data.get("remark", ""),
            partner_id=data.get("partnerId", ""),
            partner_key=data.get("partnerKey", ""),
            partner_secret=data.get("partnerSecret", ""),
            partner_name=data.get("partnerName", ""),
            net=data.get("net", ""),
            code=data.get("code", ""),
            check_man=data.get("checkMan", "")
        )
    
    def __str__(self) -> str:
        return f"WaybillOrder({self.kuaidicom}, {self.cargo}, {self.send_man.name} → {self.rec_man.name})"


@dataclass
class PrintOrder:
    """自定义打印订单类"""
    
    # 基本信息
    temp_id: str          # 模板ID
    content: Dict[str, Any]  # 打印内容
    
    # 可选参数
    order_id: str = ""    # 订单号
    callback_url: str = "" # 回调地址
    
    # 元数据
    created_at: Optional[datetime] = field(default_factory=datetime.now)
    
    def validate(self) -> None:
        """验证打印订单数据"""
        from ..utils.exceptions import ValidationError
        
        if not self.temp_id:
            raise ValidationError("模板ID不能为空", field="temp_id")
        
        if not self.content:
            raise ValidationError("打印内容不能为空", field="content")
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为API请求格式"""
        return {
            "tempId": self.temp_id,
            "content": self.content,
            "orderId": self.order_id,
            "callbackUrl": self.callback_url
        }
    
    def __str__(self) -> str:
        return f"PrintOrder({self.temp_id}, {self.order_id})"