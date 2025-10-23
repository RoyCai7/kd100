"""
人员信息数据模型
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class PersonInfo:
    """人员信息类"""
    
    name: str
    mobile: str = ""
    tel: str = ""
    print_addr: str = ""
    company: str = ""
    
    def __post_init__(self):
        """初始化后验证"""
        if not self.name:
            from ..utils.exceptions import ValidationError
            raise ValidationError("姓名不能为空", field="name")
    
    def to_dict(self) -> Dict[str, str]:
        """转换为字典格式"""
        result = {"name": self.name}
        if self.mobile:
            result["mobile"] = self.mobile
        if self.tel:
            result["tel"] = self.tel  
        if self.print_addr:
            result["printAddr"] = self.print_addr
        if self.company:
            result["company"] = self.company
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PersonInfo':
        """从字典创建实例"""
        return cls(
            name=data.get("name", ""),
            mobile=data.get("mobile", ""),
            tel=data.get("tel", ""),
            print_addr=data.get("printAddr", data.get("print_addr", "")),
            company=data.get("company", "")
        )
    
    def validate(self) -> None:
        """验证人员信息的完整性"""
        from ..utils.exceptions import ValidationError
        
        if not self.name.strip():
            raise ValidationError("姓名不能为空", field="name")
        
        if not self.mobile and not self.tel:
            raise ValidationError("手机号或电话号至少需要提供一个", field="contact")
        
        if self.mobile and len(self.mobile) not in [11, 0]:
            raise ValidationError("手机号格式不正确", field="mobile")
    
    def __str__(self) -> str:
        return f"{self.name} ({self.mobile or self.tel})"