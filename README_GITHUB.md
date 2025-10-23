# 快递100 Python SDK

一个功能完善的快递100 API Python SDK，支持物流查询、订阅推送、地址验证和电子面单创建。

## 特性

- 🔍 物流查询 - 实时查询物流状态
- 📡 物流订阅 - 自动推送状态更新  
- 📍 地址验证 - 智能地址校验
- 📦 电子面单 - 创建和管理电子面单
- 🏗️ 工业级架构 - 可扩展、易维护
- ✅ 真实环境验证 - 生产就绪

## 安装

```bash
pip install kuaidi100sdk
```

## 快速开始

```python
from kuaidi100sdk import create_client

# 创建客户端
client = create_client("your_key", "your_secret")

# 查询物流
result = client.track_waybill("运单号", "快递公司编码")

# 验证地址
is_valid = client.validate_address("北京市朝阳区建国路93号")

# 获取支持的快递公司
couriers = client.get_supported_couriers()

client.close()
```

## 文档

详细文档请查看 [README.md](README.md)

## 许可证

MIT License