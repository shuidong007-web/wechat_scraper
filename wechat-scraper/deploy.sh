#!/bin/bash

# 公众号文章抓取系统部署脚本

echo "🚀 开始部署公众号文章抓取系统..."

# 检查Python版本
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python3 未安装，请先安装Python3"
    exit 1
fi

# 创建虚拟环境
echo "📦 创建虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖包..."
pip install -r requirements.txt

# 创建日志目录
echo "📁 创建日志目录..."
mkdir -p logs

# 检查配置文件
if [ ! -f ".env" ]; then
    echo "⚠️  配置文件 .env 不存在，请复制 env.example 并填入配置"
    echo "cp env.example .env"
    echo "然后编辑 .env 文件填入你的配置"
    exit 1
fi

# 检查必要配置
echo "🔍 检查配置..."
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()

required_configs = [
    'WX_COOKIE', 'WX_TOKEN', 'FEISHU_APP_ID', 'FEISHU_APP_SECRET',
    'FEISHU_APP_TOKEN', 'FEISHU_SOURCE_TABLE_ID', 'FEISHU_ARTICLE_TABLE_ID'
]

missing = [c for c in required_configs if not os.getenv(c)]
if missing:
    print(f'❌ 缺少配置: {missing}')
    exit(1)
else:
    print('✅ 配置检查通过')
"

if [ $? -ne 0 ]; then
    echo "❌ 配置检查失败，请检查 .env 文件"
    exit 1
fi

# 测试运行
echo "🧪 测试运行..."
python3 -c "
from app import app, scraper, feishu
print('✅ 应用启动测试通过')
"

if [ $? -ne 0 ]; then
    echo "❌ 应用测试失败"
    exit 1
fi

echo "✅ 部署完成！"
echo ""
echo "📋 下一步操作："
echo "1. 启动服务: python3 app.py"
echo "2. 测试API: curl http://localhost:5000/health"
echo "3. 配置扣子工作流调用: http://your-server:5000/api/scrape"
echo ""
echo "🔧 生产环境建议使用 supervisor 或 systemd 管理进程"
