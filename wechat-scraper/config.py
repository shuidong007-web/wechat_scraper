import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 公众号配置
    WX_COOKIE = os.getenv('WX_COOKIE', '')
    WX_TOKEN = os.getenv('WX_TOKEN', '')
    
    # 飞书配置
    FEISHU_APP_ID = os.getenv('FEISHU_APP_ID', '')
    FEISHU_APP_SECRET = os.getenv('FEISHU_APP_SECRET', '')
    FEISHU_SOURCE_TABLE_ID = os.getenv('FEISHU_SOURCE_TABLE_ID', '')
    FEISHU_ARTICLE_TABLE_ID = os.getenv('FEISHU_ARTICLE_TABLE_ID', '')
    FEISHU_APP_TOKEN = os.getenv('FEISHU_APP_TOKEN', '')
    
    # API配置
    API_SECRET_KEY = os.getenv('API_SECRET_KEY', 'your-secret-key')
    
    # 爬取配置
    MAX_ARTICLES_PER_ACCOUNT = int(os.getenv('MAX_ARTICLES_PER_ACCOUNT', '10'))
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '30'))
    RETRY_TIMES = int(os.getenv('RETRY_TIMES', '3'))
    
    # Redis配置（可选，用于缓存）
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))
    REDIS_DB = int(os.getenv('REDIS_DB', '0'))
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/scraper.log')
