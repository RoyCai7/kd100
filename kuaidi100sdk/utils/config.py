"""
快递100 SDK 配置管理模块
支持多种配置方式：环境变量、配置文件、代码配置
"""

import os
import json
from typing import Optional, Dict, Any, Union
from dataclasses import dataclass, field


@dataclass
class Config:
    """快递100 SDK配置类"""
    
    # 必需的认证信息
    key: str = ""
    secret: str = ""
    
    # API相关配置
    base_url: str = "https://poll.kuaidi100.com"
    timeout: int = 30
    retry_count: int = 3
    retry_delay: float = 1.0
    
    # 日志配置
    debug: bool = False
    log_level: str = "INFO"
    log_file: Optional[str] = None
    
    # 快递公司模板配置
    template_ids: Dict[str, str] = field(default_factory=dict)
    
    # 默认配置
    default_courier: str = "zhongtong"
    default_pay_type: str = "SHIPPER"
    default_print_type: str = "IMAGE"
    
    # 高级配置
    user_agent: str = "Kuaidi100SDK/1.0.0"
    verify_ssl: bool = True
    proxy: Optional[Dict[str, str]] = None
    
    def __post_init__(self):
        """初始化后处理"""
        # 从环境变量加载配置
        self._load_from_env()
        
        # 验证必需的配置
        self._validate()
    
    def _load_from_env(self) -> None:
        """从环境变量加载配置"""
        env_mappings = {
            "KUAIDI100_KEY": "key",
            "KUAIDI100_SECRET": "secret",
            "KUAIDI100_BASE_URL": "base_url",
            "KUAIDI100_TIMEOUT": "timeout",
            "KUAIDI100_DEBUG": "debug",
            "KUAIDI100_LOG_LEVEL": "log_level",
            "KUAIDI100_LOG_FILE": "log_file"
        }
        
        for env_key, attr_name in env_mappings.items():
            env_value = os.getenv(env_key)
            if env_value:
                current_value = getattr(self, attr_name)
                if isinstance(current_value, bool):
                    setattr(self, attr_name, env_value.lower() in ('true', '1', 'yes'))
                elif isinstance(current_value, int):
                    setattr(self, attr_name, int(env_value))
                elif isinstance(current_value, float):
                    setattr(self, attr_name, float(env_value))
                else:
                    setattr(self, attr_name, env_value)
        
        # 加载模板ID配置
        template_env = os.getenv("KUAIDI100_TEMPLATES")
        if template_env:
            try:
                self.template_ids.update(json.loads(template_env))
            except json.JSONDecodeError:
                pass
    
    def _validate(self) -> None:
        """验证配置的有效性"""
        from .exceptions import ValidationError
        
        if not self.key:
            raise ValidationError("KEY不能为空", field="key")
        
        if not self.secret:
            raise ValidationError("SECRET不能为空", field="secret")
        
        if self.timeout <= 0:
            raise ValidationError("超时时间必须大于0", field="timeout")
        
        if self.retry_count < 0:
            raise ValidationError("重试次数不能为负数", field="retry_count")
    
    @classmethod
    def from_file(cls, config_file: str) -> 'Config':
        """从配置文件加载配置"""
        if not os.path.exists(config_file):
            raise FileNotFoundError(f"配置文件不存在: {config_file}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            if config_file.endswith('.json'):
                config_data = json.load(f)
            else:
                # 支持简单的键值对格式
                config_data = {}
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        config_data[key.strip()] = value.strip()
        
        return cls(**config_data)
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'Config':
        """从字典创建配置"""
        return cls(**config_dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "key": self.key,
            "secret": self.secret,
            "base_url": self.base_url,
            "timeout": self.timeout,
            "retry_count": self.retry_count,
            "retry_delay": self.retry_delay,
            "debug": self.debug,
            "log_level": self.log_level,
            "log_file": self.log_file,
            "template_ids": self.template_ids,
            "default_courier": self.default_courier,
            "default_pay_type": self.default_pay_type,
            "default_print_type": self.default_print_type,
            "user_agent": self.user_agent,
            "verify_ssl": self.verify_ssl,
            "proxy": self.proxy
        }
    
    def get_template_id(self, courier_code: str) -> Optional[str]:
        """获取指定快递公司的模板ID"""
        return self.template_ids.get(courier_code)
    
    def set_template_id(self, courier_code: str, template_id: str) -> None:
        """设置快递公司模板ID"""
        self.template_ids[courier_code] = template_id
    
    def update(self, **kwargs) -> None:
        """更新配置"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        # 重新验证
        self._validate()
    
    def __repr__(self) -> str:
        return f"Config(key='{self.key[:8]}...', base_url='{self.base_url}')"


# 预定义的环境配置
class Environment:
    """环境配置常量"""
    
    @staticmethod
    def get_production_config(**kwargs):
        """获取生产环境配置"""
        return Config(
            key=kwargs.get("key", ""),
            secret=kwargs.get("secret", ""),
            base_url="https://poll.kuaidi100.com",
            debug=False,
            log_level="WARNING",
            **kwargs
        )
    
    @staticmethod
    def get_development_config(**kwargs):
        """获取开发环境配置"""
        return Config(
            key=kwargs.get("key", ""),
            secret=kwargs.get("secret", ""),
            base_url="https://poll.kuaidi100.com",
            debug=True,
            log_level="DEBUG",
            **kwargs
        )
    
    @staticmethod
    def get_testing_config(**kwargs):
        """获取测试环境配置"""
        return Config(
            key=kwargs.get("key", ""),
            secret=kwargs.get("secret", ""),
            base_url="https://poll.kuaidi100.com",
            debug=True,
            log_level="DEBUG",
            timeout=10,
            retry_count=1,
            **kwargs
        )


def create_config_from_env(env: str = "production", **kwargs) -> Config:
    """
    根据环境名称创建配置
    
    Args:
        env: 环境名称 (production, development, testing)
        **kwargs: 额外配置参数
        
    Returns:
        Config: 配置实例
    """
    if env.lower() == "development":
        return Environment.get_development_config(**kwargs)
    elif env.lower() == "testing":
        return Environment.get_testing_config(**kwargs)
    else:
        return Environment.get_production_config(**kwargs)