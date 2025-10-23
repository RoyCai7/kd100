"""
网络工具模块
处理HTTP请求、重试、签名等
"""

import hashlib
import json
import time
import requests
from typing import Dict, Any, Optional
from ..utils.config import Config
from ..utils.exceptions import NetworkError, APIError, RateLimitError


class NetworkClient:
    """网络请求客户端"""
    
    def __init__(self, config: Config):
        self.config = config
        self.session = requests.Session()
        
        # 设置默认headers
        self.session.headers.update({
            "User-Agent": config.user_agent,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
        })
        
        # 代理设置
        if config.proxy:
            self.session.proxies.update(config.proxy)
        
        # SSL验证设置
        self.session.verify = config.verify_ssl
    
    def generate_signature(self, param: str, t: str) -> str:
        """
        生成MD5签名
        
        Args:
            param: 请求参数JSON字符串
            t: 时间戳
            
        Returns:
            str: MD5签名
        """
        sign_str = f"{param}{t}{self.config.key}{self.config.secret}"
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest().upper()
    
    def make_request(self, url: str, data: Dict[str, Any], 
                    method: str = "POST") -> Dict[str, Any]:
        """
        发送HTTP请求
        
        Args:
            url: 请求URL
            data: 请求数据
            method: HTTP方法
            
        Returns:
            Dict[str, Any]: 响应数据
            
        Raises:
            NetworkError: 网络错误
            APIError: API错误
            RateLimitError: 频率限制错误
        """
        # 准备请求参数
        t = str(int(time.time() * 1000))
        param = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
        sign = self.generate_signature(param, t)
        
        request_data = {
            "schema": "json",
            "param": param,
            "t": t,
            "sign": sign,
            "key": self.config.key
        }
        
        # 发送请求（带重试）
        last_exception = None
        for attempt in range(self.config.retry_count + 1):
            try:
                if method.upper() == "POST":
                    response = self.session.post(
                        url, 
                        data=request_data,
                        timeout=self.config.timeout
                    )
                else:
                    response = self.session.get(
                        url,
                        params=request_data,
                        timeout=self.config.timeout
                    )
                
                # 检查HTTP状态码
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 60))
                    raise RateLimitError(
                        "请求频率超过限制", 
                        retry_after=retry_after
                    )
                
                response.raise_for_status()
                
                # 解析响应
                try:
                    response_data = response.json()
                except json.JSONDecodeError:
                    raise APIError(f"响应数据格式错误: {response.text}")
                
                # 记录调试信息
                if self.config.debug:
                    print(f"Request URL: {url}")
                    print(f"Request Data: {request_data}")
                    print(f"Response: {response_data}")
                
                return response_data
                
            except requests.exceptions.ConnectionError as e:
                last_exception = NetworkError(f"连接错误: {str(e)}")
            except requests.exceptions.Timeout as e:
                last_exception = NetworkError(f"请求超时: {str(e)}")
            except requests.exceptions.RequestException as e:
                last_exception = NetworkError(f"请求失败: {str(e)}")
            except RateLimitError:
                # 频率限制不重试
                raise
            
            # 重试延迟
            if attempt < self.config.retry_count:
                time.sleep(self.config.retry_delay * (attempt + 1))
        
        # 所有重试都失败了
        raise last_exception or NetworkError("请求失败")
    
    def close(self):
        """关闭会话"""
        self.session.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class ResponseHandler:
    """响应处理器"""
    
    @staticmethod
    def handle_response(response_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理API响应
        
        Args:
            response_data: 原始响应数据
            
        Returns:
            Dict[str, Any]: 处理后的响应数据
            
        Raises:
            相应的异常类
        """
        from ..utils.exceptions import handle_api_error
        
        # 检查是否有错误
        handle_api_error(response_data)
        
        return response_data