"""
快递100 Python SDK 安装脚本
"""

from setuptools import setup, find_packages
import os

# 读取README文件
def read_file(filename):
    with open(os.path.join(os.path.dirname(__file__), filename), encoding='utf-8') as f:
        return f.read()

# SDK版本信息
VERSION = "1.0.0"

setup(
    # 基本信息
    name="kuaidi100sdk",
    version=VERSION,
    description="快递100 Python SDK - 工业级快递电子面单和自定义打印解决方案",
    long_description=read_file("README.md"),
    long_description_content_type="text/markdown",
    
    # 作者信息
    author="快递100团队",
    author_email="support@kuaidi100.com",
    url="https://github.com/kuaidi100/kuaidi100-python-sdk",
    
    # 分类信息
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers", 
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "Topic :: Office/Business :: Scheduling",
    ],
    
    # 关键词
    keywords=[
        "kuaidi100", "express", "logistics", "waybill", "printing", 
        "快递", "物流", "面单", "打印", "电子面单"
    ],
    
    # 包信息
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    
    # Python版本要求
    python_requires=">=3.7",
    
    # 依赖包
    install_requires=[
        "requests>=2.25.0",
        "dataclasses>=0.8;python_version<'3.7'",
    ],
    
    # 可选依赖
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
            "black>=21.0.0",
            "flake8>=3.8.0",
            "mypy>=0.800",
        ],
        "docs": [
            "sphinx>=3.0.0",
            "sphinx-rtd-theme>=0.5.0",
        ],
    },
    
    # 项目链接
    project_urls={
        "Bug Reports": "https://github.com/kuaidi100/kuaidi100-python-sdk/issues",
        "Source": "https://github.com/kuaidi100/kuaidi100-python-sdk",
        "Documentation": "https://kuaidi100-python-sdk.readthedocs.io/",
        "API Reference": "https://api.kuaidi100.com/",
    },
    
    # 许可证
    license="MIT",
    
    # 入口点
    entry_points={
        "console_scripts": [
            "kuaidi100=kuaidi100sdk.cli:main",
        ],
    },
)