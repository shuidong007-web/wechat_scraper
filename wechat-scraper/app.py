from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from scraper import WeChatScraper, FeishuAPI
from config import Config
from datetime import datetime
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor
import threading

app = Flask(__name__)

# 配置限流
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

# 创建日志目录
os.makedirs('logs', exist_ok=True)

# 配置日志
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 初始化
scraper = WeChatScraper()
feishu = FeishuAPI()

# 线程锁，用于保护共享资源
lock = threading.Lock()

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok', 
        'time': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/check-cookie', methods=['GET'])
def check_cookie():
    """检查Cookie有效性"""
    try:
        is_valid = scraper.check_cookie_validity()
        return jsonify({
            'success': True,
            'cookie_valid': is_valid,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f'检查Cookie失败: {str(e)}')
        return jsonify({'error': str(e)}), 500

@app.route('/api/test-feishu', methods=['GET'])
def test_feishu():
    """测试飞书连接"""
    try:
        # 测试获取订阅源列表
        records = feishu.get_records(Config.FEISHU_SOURCE_TABLE_ID)
        return jsonify({
            'success': True,
            'record_count': len(records),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f'测试飞书连接失败: {str(e)}')
        return jsonify({'error': str(e)}), 500

def scrape_single_account(record):
    """抓取单个账号的文章"""
    fields = record.get('fields', {})
    account_name = fields.get('公众号名称', '')
    biz = fields.get('公众号biz', '')
    record_id = record.get('record_id')
    
    logger.info(f'开始抓取: {account_name}')
    
    try:
        # 抓取文章列表
        result = scraper.get_articles(biz, Config.MAX_ARTICLES_PER_ACCOUNT)
        
        if not result.get('success'):
            logger.error(f'抓取失败: {account_name} - {result.get("error")}')
            
            # 更新状态为失败
            feishu.update_record(
                Config.FEISHU_SOURCE_TABLE_ID,
                record_id,
                {'抓取状态': '失败'}
            )
            return {
                'account_name': account_name,
                'success': False,
                'error': result.get('error'),
                'articles_count': 0
            }
        
        articles = result.get('articles', [])
        logger.info(f'{account_name} 获取到 {len(articles)} 篇文章')
        
        saved_count = 0
        
        # 保存每篇文章
        for article in articles:
            try:
                # 检查文章是否已存在
                if feishu.is_article_exists(Config.FEISHU_ARTICLE_TABLE_ID, article['link']):
                    logger.info(f'文章已存在，跳过: {article["title"]}')
                    continue
                
                # 获取文章详细内容
                content_result = scraper.get_article_content(article['link'])
                full_content = content_result.get('content', '') if content_result.get('success') else ''
                
                # 转换时间戳
                publish_time = datetime.fromtimestamp(
                    article['create_time']
                ).strftime('%Y-%m-%d %H:%M:%S')
                
                # 构建字段数据
                article_fields = {
                    '文章标题': article['title'],
                    '公众号名称': account_name,
                    '作者': article['author'],
                    '文章摘要': article['digest'],
                    '封面图URL': article['cover'],
                    '文章正文': full_content,
                    '原文链接': article['link'],
                    '发布时间': publish_time,
                    '抓取时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    '阅读数': article.get('read_num', 0),
                    '点赞数': article.get('like_num', 0),
                    '文章状态': '未读'
                }
                
                # 保存到飞书
                success = feishu.add_record(
                    Config.FEISHU_ARTICLE_TABLE_ID,
                    article_fields
                )
                
                if success:
                    saved_count += 1
                    logger.info(f'保存成功: {article["title"]}')
                else:
                    logger.error(f'保存失败: {article["title"]}')
                
                # 避免请求过快
                time.sleep(1)
                
            except Exception as e:
                logger.error(f'处理文章失败: {article.get("title", "未知")} - {str(e)}')
                continue
        
        # 更新订阅源的抓取状态
        feishu.update_record(
            Config.FEISHU_SOURCE_TABLE_ID,
            record_id,
            {
                '最后抓取时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '抓取状态': '成功'
            }
        )
        
        return {
            'account_name': account_name,
            'success': True,
            'articles_count': saved_count,
            'error': None
        }
        
    except Exception as e:
        logger.error(f'抓取账号异常: {account_name} - {str(e)}')
        return {
            'account_name': account_name,
            'success': False,
            'error': str(e),
            'articles_count': 0
        }

@app.route('/api/scrape', methods=['POST'])
@limiter.limit("10 per hour")
def scrape_articles():
    """
    主要抓取接口
    """
    # 验证请求
    secret = request.headers.get('X-API-Secret')
    if secret != Config.API_SECRET_KEY:
        logger.warning(f'未授权访问尝试: {request.remote_addr}')
        return jsonify({'error': '未授权访问'}), 401
    
    try:
        logger.info('开始执行文章抓取任务')
        start_time = time.time()
        
        # 1. 从飞书获取订阅列表
        source_records = feishu.get_records(Config.FEISHU_SOURCE_TABLE_ID)
        logger.info(f'获取到 {len(source_records)} 个订阅源')
        
        if not source_records:
            return jsonify({
                'success': False,
                'error': '未找到订阅源',
                'timestamp': datetime.now().isoformat()
            })
        
        # 过滤启用的订阅源
        enabled_records = [
            record for record in source_records 
            if record.get('fields', {}).get('启用状态') == '是'
        ]
        
        logger.info(f'启用的订阅源: {len(enabled_records)} 个')
        
        if not enabled_records:
            return jsonify({
                'success': False,
                'error': '没有启用的订阅源',
                'timestamp': datetime.now().isoformat()
            })
        
        total_scraped = 0
        failed_accounts = []
        success_accounts = []
        
        # 2. 并发抓取（限制并发数）
        max_workers = min(3, len(enabled_records))  # 最多3个并发
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(scrape_single_account, record) for record in enabled_records]
            
            for future in futures:
                try:
                    result = future.result(timeout=300)  # 5分钟超时
                    
                    if result['success']:
                        total_scraped += result['articles_count']
                        success_accounts.append(result['account_name'])
                        logger.info(f'账号抓取成功: {result["account_name"]}, 文章数: {result["articles_count"]}')
                    else:
                        failed_accounts.append({
                            'account': result['account_name'],
                            'error': result['error']
                        })
                        logger.error(f'账号抓取失败: {result["account_name"]} - {result["error"]}')
                        
                except Exception as e:
                    logger.error(f'处理抓取结果异常: {str(e)}')
                    failed_accounts.append({
                        'account': '未知',
                        'error': str(e)
                    })
        
        end_time = time.time()
        duration = round(end_time - start_time, 2)
        
        logger.info(f'抓取任务完成，耗时: {duration}秒，共保存 {total_scraped} 篇文章')
        
        return jsonify({
            'success': True,
            'total_scraped': total_scraped,
            'success_accounts': success_accounts,
            'failed_accounts': failed_accounts,
            'duration_seconds': duration,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f'抓取任务失败: {str(e)}', exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    try:
        # 获取订阅源统计
        source_records = feishu.get_records(Config.FEISHU_SOURCE_TABLE_ID)
        enabled_count = len([r for r in source_records if r.get('fields', {}).get('启用状态') == '是'])
        
        # 获取文章统计（最近7天）
        from datetime import timedelta
        seven_days_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        filter_condition = f'抓取时间 >= "{seven_days_ago}"'
        article_records = feishu.get_records(Config.FEISHU_ARTICLE_TABLE_ID, filter_condition)
        
        return jsonify({
            'success': True,
            'stats': {
                'total_sources': len(source_records),
                'enabled_sources': enabled_count,
                'articles_last_7_days': len(article_records),
                'last_check': datetime.now().isoformat()
            }
        })
    except Exception as e:
        logger.error(f'获取统计信息失败: {str(e)}')
        return jsonify({'error': str(e)}), 500

@app.errorhandler(429)
def ratelimit_handler(e):
    """限流处理"""
    return jsonify({'error': '请求过于频繁，请稍后再试'}), 429

@app.errorhandler(500)
def internal_error_handler(e):
    """内部错误处理"""
    logger.error(f'内部服务器错误: {str(e)}')
    return jsonify({'error': '内部服务器错误'}), 500

if __name__ == '__main__':
    # 检查必要的配置
    required_configs = [
        'WX_COOKIE', 'WX_TOKEN', 'FEISHU_APP_ID', 'FEISHU_APP_SECRET',
        'FEISHU_APP_TOKEN', 'FEISHU_SOURCE_TABLE_ID', 'FEISHU_ARTICLE_TABLE_ID'
    ]
    
    missing_configs = [config for config in required_configs if not getattr(Config, config)]
    
    if missing_configs:
        logger.error(f'缺少必要配置: {", ".join(missing_configs)}')
        logger.error('请检查 .env 文件或环境变量')
        exit(1)
    
    # Render部署配置
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    logger.info('启动公众号文章抓取服务...')
    app.run(host='0.0.0.0', port=port, debug=debug)
