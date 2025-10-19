#!/usr/bin/env python3
"""
本地测试启动脚本
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    print("🚀 启动公众号文章抓取系统 - 本地测试版")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        sys.exit(1)
    
    # 检查是否存在配置文件
    if not os.path.exists('local.env'):
        print("❌ 配置文件 local.env 不存在")
        print("请先运行: cp local.env .env")
        sys.exit(1)
    
    # 复制配置文件
    if not os.path.exists('.env'):
        print("📋 复制配置文件...")
        subprocess.run(['cp', 'local.env', '.env'], check=True)
        print("✅ 配置文件已复制")
    
    # 创建日志目录
    os.makedirs('logs', exist_ok=True)
    print("📁 日志目录已创建")
    
    # 检查依赖
    print("🔍 检查依赖包...")
    try:
        import flask
        import requests
        import beautifulsoup4
        print("✅ 依赖包检查通过")
    except ImportError as e:
        print(f"❌ 缺少依赖包: {e}")
        print("请运行: pip install -r requirements.txt")
        sys.exit(1)
    
    print("\n🎯 本地测试配置信息:")
    print("-" * 30)
    print("🌐 服务地址: http://localhost:5000")
    print("🔑 API密钥: local-test-2024-key")
    print("📊 健康检查: http://localhost:5000/health")
    print("🕷️ 抓取接口: http://localhost:5000/api/scrape")
    print("-" * 30)
    
    print("\n📋 测试命令:")
    print("1. 健康检查:")
    print("   curl http://localhost:5000/health")
    print()
    print("2. 检查Cookie:")
    print("   curl http://localhost:5000/api/check-cookie")
    print()
    print("3. 测试飞书连接:")
    print("   curl http://localhost:5000/api/test-feishu")
    print()
    print("4. 手动抓取:")
    print("   curl -X POST http://localhost:5000/api/scrape \\")
    print("     -H \"X-API-Secret: local-test-2024-key\" \\")
    print("     -H \"Content-Type: application/json\"")
    print()
    print("5. 运行完整测试:")
    print("   python3 test_api.py")
    
    print("\n🚀 启动服务...")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    # 启动Flask应用
    try:
        from app import app
        app.run(host='0.0.0.0', port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
