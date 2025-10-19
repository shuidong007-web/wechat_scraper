#!/usr/bin/env python3
"""
API测试脚本
用于测试公众号文章抓取系统的各个接口
"""

import requests
import json
import time
from datetime import datetime

# 配置
BASE_URL = "http://localhost:5000"
API_SECRET = "local-test-2024-key"  # 本地测试API密钥

def test_health():
    """测试健康检查接口"""
    print("🔍 测试健康检查...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 健康检查通过: {data}")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {str(e)}")
        return False

def test_cookie():
    """测试Cookie有效性"""
    print("🍪 测试Cookie有效性...")
    try:
        response = requests.get(f"{BASE_URL}/api/check-cookie", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('cookie_valid'):
                print("✅ Cookie有效")
                return True
            else:
                print("❌ Cookie已失效，请更新")
                return False
        else:
            print(f"❌ Cookie检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cookie检查异常: {str(e)}")
        return False

def test_feishu():
    """测试飞书连接"""
    print("📊 测试飞书连接...")
    try:
        response = requests.get(f"{BASE_URL}/api/test-feishu", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 飞书连接成功，记录数: {data.get('record_count', 0)}")
            return True
        else:
            print(f"❌ 飞书连接失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 飞书连接异常: {str(e)}")
        return False

def test_stats():
    """测试统计信息"""
    print("📈 获取统计信息...")
    try:
        response = requests.get(f"{BASE_URL}/api/stats", timeout=10)
        if response.status_code == 200:
            data = response.json()
            stats = data.get('stats', {})
            print(f"✅ 统计信息获取成功:")
            print(f"   - 总订阅源: {stats.get('total_sources', 0)}")
            print(f"   - 启用订阅源: {stats.get('enabled_sources', 0)}")
            print(f"   - 近7天文章: {stats.get('articles_last_7_days', 0)}")
            return True
        else:
            print(f"❌ 统计信息获取失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 统计信息获取异常: {str(e)}")
        return False

def test_scrape():
    """测试抓取功能"""
    print("🕷️ 测试文章抓取...")
    try:
        headers = {
            'X-API-Secret': API_SECRET,
            'Content-Type': 'application/json'
        }
        
        response = requests.post(
            f"{BASE_URL}/api/scrape",
            headers=headers,
            json={'test': True},
            timeout=300  # 5分钟超时
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✅ 抓取成功:")
                print(f"   - 抓取文章数: {data.get('total_scraped', 0)}")
                print(f"   - 成功账号: {data.get('success_accounts', [])}")
                print(f"   - 失败账号: {data.get('failed_accounts', [])}")
                print(f"   - 耗时: {data.get('duration_seconds', 0)}秒")
                return True
            else:
                print(f"❌ 抓取失败: {data.get('error')}")
                return False
        else:
            print(f"❌ 抓取请求失败: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 抓取测试异常: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始API测试...")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"测试地址: {BASE_URL}")
    print("-" * 50)
    
    # 测试结果
    results = []
    
    # 1. 健康检查
    results.append(("健康检查", test_health()))
    
    # 2. Cookie检查
    results.append(("Cookie检查", test_cookie()))
    
    # 3. 飞书连接
    results.append(("飞书连接", test_feishu()))
    
    # 4. 统计信息
    results.append(("统计信息", test_stats()))
    
    # 5. 抓取测试（可选）
    print("\n是否执行抓取测试？(y/n): ", end="")
    if input().lower() == 'y':
        results.append(("文章抓取", test_scrape()))
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("📋 测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print("-" * 50)
    print(f"总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统运行正常")
    else:
        print("⚠️ 部分测试失败，请检查配置和日志")
    
    print(f"测试完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
