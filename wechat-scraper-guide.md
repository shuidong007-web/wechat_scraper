# 公众号文章自动抓取系统完整实现方案

## 🎯 目标需求

在飞书多维表格中预设订阅的公众号列表，每天凌晨00:00自动抓取所有订阅公众号的最新文章，提取标题、简介、封面、全文、链接并存储到飞书表格中，实现完全自动化。

---

## 🏗️ 完整系统架构

```
飞书多维表格（订阅源）
         ↓
    定时触发器（00:00）
         ↓
    扣子定时工作流
         ↓
    爬虫服务器 API
         ↓
    公众号平台
         ↓
    数据清洗&解析
         ↓
飞书多维表格（文章库）
         ↓
    飞书机器人通知
```

---

## 📊 第一步：飞书多维表格设计

### 表格1：订阅公众号列表（source_table）

创建路径：飞书 → 文档 → 新建多维表格

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| 公众号名称 | 文本 | 公众号显示名称 | 人民日报 |
| 公众号biz | 文本 | 公众号唯一标识 | MzA3MDM3NjE5Mg== |
| 启用状态 | 单选 | 是/否 | 是 |
| 最后抓取时间 | 日期 | 记录最后成功抓取时间 | 2025-10-18 00:05:23 |
| 抓取状态 | 单选 | 成功/失败/等待中 | 成功 |
| 备注 | 文本 | 额外说明 | 每日抓取前10篇 |

**操作步骤：**
1. 打开飞书，新建多维表格
2. 按照上表添加字段
3. 预先录入你要订阅的公众号信息
4. 记录表格URL中的 `app_token` 和 `table_id`

### 表格2：文章内容库（article_table）

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| 文章标题 | 文本 | 完整标题 | 2025年经济政策解读 |
| 公众号名称 | 文本 | 来源公众号 | 人民日报 |
| 作者 | 文本 | 文章作者 | 张三 |
| 文章摘要 | 多行文本 | 文章描述/导语 | 本文分析了... |
| 封面图URL | URL | 封面图片链接 | https://mmbiz.qpic.cn/... |
| 文章正文 | 多行文本 | HTML格式正文 | `<p>正文内容...</p>` |
| 原文链接 | URL | 公众号文章链接 | https://mp.weixin.qq.com/s/... |
| 发布时间 | 日期 | 文章发布时间 | 2025-10-17 18:30:00 |
| 抓取时间 | 日期 | 系统抓取时间 | 2025-10-18 00:02:15 |
| 阅读数 | 数字 | 阅读量（可选） | 10000 |
| 点赞数 | 数字 | 在看数（可选） | 500 |
| 文章状态 | 单选 | 已读/未读/已归档 | 未读 |

**操作步骤：**
1. 新建第二个多维表格
2. 添加上述字段
3. 记录 `app_token` 和 `table_id`

---

## 🔧 第二步：部署爬虫服务器

由于微信公众号没有公开API，需要自建爬虫服务。这里提供完整的实现方案。

### 方案选择：Python Flask + Selenium + 公众号后台

#### 2.1 准备工作

**环境要求：**
- 云服务器（阿里云/腾讯云/AWS）
- Python 3.8+
- Chrome + ChromeDriver

**获取公众号 Cookie 和 Token：**

1. 登录微信公众平台：https://mp.weixin.qq.com/
2. 打开浏览器开发者工具（F12）
3. 进入"素材管理"页面
4. 在 Network 中找到任意请求
5. 复制 Cookie 和 token 值

示例：
```
Cookie: pgv_pvi=...; RK=...; ptcz=...; 
token: 1234567890
```

#### 2.2 完整爬虫代码

创建项目文件夹：
```bash
mkdir wechat-scraper
cd wechat-scraper
```

**文件结构：**
```
wechat-scraper/
├── app.py              # Flask API 主程序
├── scraper.py          # 爬虫核心逻辑
├── config.py           # 配置文件
├── requirements.txt    # 依赖包
└── logs/              # 日志目录
```

**requirements.txt**
```txt
flask==3.0.0
requests==2.31.0
beautifulsoup4==4.12.2
lxml==4.9.3
selenium==4.15.0
fake-useragent==1.4.0
python-dotenv==1.0.0
feishu-api==0.1.0
```

**config.py**
```python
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
    MAX_ARTICLES_PER_ACCOUNT = 10  # 每个公众号最多抓取文章数
    REQUEST_TIMEOUT = 30  # 请求超时时间（秒）
    RETRY_TIMES = 3  # 失败重试次数
```

**scraper.py**
```python
import requests
import time
import json
from bs4 import BeautifulSoup
from datetime import datetime
from config import Config

class WeChatScraper:
    def __init__(self):
        self.cookie = Config.WX_COOKIE
        self.token = Config.WX_TOKEN
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Cookie': self.cookie,
            'Referer': 'https://mp.weixin.qq.com/'
        }
    
    def get_articles(self, biz, count=10):
        """
        获取指定公众号的文章列表
        :param biz: 公众号的唯一标识
        :param count: 获取文章数量
        :return: 文章列表
        """
        url = 'https://mp.weixin.qq.com/cgi-bin/appmsg'
        
        params = {
            'action': 'list_ex',
            'begin': '0',
            'count': str(count),
            'fakeid': biz,
            'type': '9',
            'token': self.token,
            'lang': 'zh_CN',
            'f': 'json',
            'ajax': '1'
        }
        
        try:
            response = requests.get(
                url, 
                headers=self.headers, 
                params=params,
                timeout=Config.REQUEST_TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('base_resp', {}).get('ret') == 0:
                    articles = []
                    app_msg_list = data.get('app_msg_list', [])
                    
                    for item in app_msg_list:
                        article = {
                            'title': item.get('title', ''),
                            'author': item.get('author', ''),
                            'digest': item.get('digest', ''),
                            'cover': item.get('cover', ''),
                            'link': item.get('link', ''),
                            'create_time': item.get('create_time', 0),
                            'update_time': item.get('update_time', 0),
                        }
                        articles.append(article)
                    
                    return {'success': True, 'articles': articles}
                else:
                    return {'success': False, 'error': 'Cookie或Token失效'}
            else:
                return {'success': False, 'error': f'HTTP {response.status_code}'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_article_content(self, url):
        """
        获取文章详细内容
        :param url: 文章链接
        :return: 文章HTML内容
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=Config.REQUEST_TIMEOUT)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'lxml')
                
                # 提取文章正文
                content_div = soup.find('div', {'id': 'js_content'})
                if content_div:
                    return {'success': True, 'content': str(content_div)}
                else:
                    return {'success': False, 'error': '无法提取文章内容'}
            else:
                return {'success': False, 'error': f'HTTP {response.status_code}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}


class FeishuAPI:
    def __init__(self):
        self.app_id = Config.FEISHU_APP_ID
        self.app_secret = Config.FEISHU_APP_SECRET
        self.app_token = Config.FEISHU_APP_TOKEN
        self.access_token = None
        self.token_expire_time = 0
    
    def get_tenant_access_token(self):
        """获取飞书 tenant_access_token"""
        if self.access_token and time.time() < self.token_expire_time:
            return self.access_token
        
        url = 'https://open.feishu.cn/open-api/auth/v3/tenant_access_token/internal'
        payload = {
            'app_id': self.app_id,
            'app_secret': self.app_secret
        }
        
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            self.access_token = data.get('tenant_access_token')
            self.token_expire_time = time.time() + data.get('expire', 7200) - 300
            return self.access_token
        return None
    
    def get_records(self, table_id, filter_condition=None):
        """
        查询飞书多维表格记录
        :param table_id: 表格ID
        :param filter_condition: 筛选条件
        :return: 记录列表
        """
        token = self.get_tenant_access_token()
        url = f'https://open.feishu.cn/open-api/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/search'
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'page_size': 500
        }
        if filter_condition:
            payload['filter'] = filter_condition
        
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            return response.json().get('data', {}).get('items', [])
        return []
    
    def add_record(self, table_id, fields):
        """
        添加记录到飞书表格
        :param table_id: 表格ID
        :param fields: 字段数据
        :return: 是否成功
        """
        token = self.get_tenant_access_token()
        url = f'https://open.feishu.cn/open-api/bitable/v1/apps/{self.app_token}/tables/{table_id}/records'
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {'fields': fields}
        
        response = requests.post(url, headers=headers, json=payload)
        return response.status_code == 200
    
    def update_record(self, table_id, record_id, fields):
        """更新记录"""
        token = self.get_tenant_access_token()
        url = f'https://open.feishu.cn/open-api/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/{record_id}'
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {'fields': fields}
        
        response = requests.put(url, headers=headers, json=payload)
        return response.status_code == 200
```

**app.py**
```python
from flask import Flask, request, jsonify
from scraper import WeChatScraper, FeishuAPI
from config import Config
from datetime import datetime
import logging

app = Flask(__name__)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 初始化
scraper = WeChatScraper()
feishu = FeishuAPI()


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({'status': 'ok', 'time': datetime.now().isoformat()})


@app.route('/api/scrape', methods=['POST'])
def scrape_articles():
    """
    主要抓取接口
    """
    # 验证请求
    secret = request.headers.get('X-API-Secret')
    if secret != Config.API_SECRET_KEY:
        return jsonify({'error': '未授权访问'}), 401
    
    try:
        logger.info('开始执行文章抓取任务')
        
        # 1. 从飞书获取订阅列表
        source_records = feishu.get_records(Config.FEISHU_SOURCE_TABLE_ID)
        logger.info(f'获取到 {len(source_records)} 个订阅源')
        
        total_scraped = 0
        failed_accounts = []
        
        # 2. 遍历每个订阅源
        for record in source_records:
            fields = record.get('fields', {})
            
            # 检查是否启用
            if fields.get('启用状态') != '是':
                continue
            
            account_name = fields.get('公众号名称', '')
            biz = fields.get('公众号biz', '')
            record_id = record.get('record_id')
            
            logger.info(f'开始抓取: {account_name}')
            
            # 3. 抓取文章列表
            result = scraper.get_articles(biz, Config.MAX_ARTICLES_PER_ACCOUNT)
            
            if not result.get('success'):
                logger.error(f'抓取失败: {account_name} - {result.get("error")}')
                failed_accounts.append(account_name)
                
                # 更新状态为失败
                feishu.update_record(
                    Config.FEISHU_SOURCE_TABLE_ID,
                    record_id,
                    {'抓取状态': '失败'}
                )
                continue
            
            articles = result.get('articles', [])
            logger.info(f'{account_name} 获取到 {len(articles)} 篇文章')
            
            # 4. 保存每篇文章
            for article in articles:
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
                    '文章状态': '未读'
                }
                
                # 保存到飞书
                success = feishu.add_record(
                    Config.FEISHU_ARTICLE_TABLE_ID,
                    article_fields
                )
                
                if success:
                    total_scraped += 1
                    logger.info(f'保存成功: {article["title"]}')
                
                # 避免请求过快
                import time
                time.sleep(2)
            
            # 5. 更新订阅源的抓取状态
            feishu.update_record(
                Config.FEISHU_SOURCE_TABLE_ID,
                record_id,
                {
                    '最后抓取时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    '抓取状态': '成功'
                }
            )
        
        logger.info(f'抓取任务完成，共保存 {total_scraped} 篇文章')
        
        return jsonify({
            'success': True,
            'total_scraped': total_scraped,
            'failed_accounts': failed_accounts,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f'抓取任务失败: {str(e)}', exc_info=True)
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
```

**.env 配置文件**
```env
# 公众号配置
WX_COOKIE=your_cookie_here
WX_TOKEN=your_token_here

# 飞书配置
FEISHU_APP_ID=cli_xxxxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxxxxxx
FEISHU_APP_TOKEN=bascnxxxxxxxxxxxxxx
FEISHU_SOURCE_TABLE_ID=tblxxxxxxxxxxxxxx
FEISHU_ARTICLE_TABLE_ID=tblxxxxxxxxxxxxxx

# API密钥
API_SECRET_KEY=your-secret-key-here
```

#### 2.3 部署爬虫服务

**在云服务器上部署：**

```bash
# 1. 连接服务器
ssh root@your-server-ip

# 2. 安装依赖
apt update
apt install python3 python3-pip -y

# 3. 上传代码
# 使用 scp 或 git clone

# 4. 安装 Python 包
cd wechat-scraper
pip3 install -r requirements.txt

# 5. 配置环境变量
nano .env
# 填入你的配置

# 6. 测试运行
python3 app.py

# 7. 使用 supervisor 守护进程
apt install supervisor -y
nano /etc/supervisor/conf.d/wechat-scraper.conf
```

**supervisor 配置：**
```ini
[program:wechat-scraper]
command=python3 /root/wechat-scraper/app.py
directory=/root/wechat-scraper
user=root
autostart=true
autorestart=true
stderr_logfile=/var/log/wechat-scraper.err.log
stdout_logfile=/var/log/wechat-scraper.out.log
```

```bash
# 启动服务
supervisorctl reread
supervisorctl update
supervisorctl start wechat-scraper
```

---

## ⚙️ 第三步：创建扣子定时工作流

### 3.1 创建工作流

1. 登录扣子：https://www.coze.cn/
2. 进入"工作空间" → "工作流"
3. 点击"创建工作流"
4. 命名：公众号文章定时抓取

### 3.2 配置工作流节点

#### 节点1：定时触发器（Schedule Trigger）

- **类型**：定时触发
- **Cron 表达式**：`0 0 * * *` （每天00:00执行）
- **时区**：Asia/Shanghai

#### 节点2：HTTP Request - 调用爬虫API

- **方法**：POST
- **URL**：`http://your-server-ip:5000/api/scrape`
- **Headers**：
  ```json
  {
    "Content-Type": "application/json",
    "X-API-Secret": "your-secret-key-here"
  }
  ```
- **Body**：
  ```json
  {
    "trigger": "schedule",
    "timestamp": "{{$now}}"
  }
  ```
- **超时时间**：300秒（5分钟）

#### 节点3：判断节点（Condition）

- **条件**：检查 HTTP 响应状态
- **表达式**：`{{http_response.success}} == true`

#### 节点4A：成功分支 - 飞书通知

- **插件**：飞书机器人
- **类型**：发送消息
- **消息内容**：
  ```
  ✅ 公众号文章抓取成功
  
  📊 统计信息：
  - 抓取文章数：{{http_response.total_scraped}}
  - 执行时间：{{http_response.timestamp}}
  - 失败账号：{{http_response.failed_accounts}}
  
  请前往飞书表格查看详情 👉
  ```

#### 节点4B：失败分支 - 告警通知

- **插件**：飞书机器人
- **类型**：发送消息
- **消息内容**：
  ```
  ❌ 公众号文章抓取失败
  
  错误信息：{{http_response.error}}
  执行时间：{{$now}}
  
  请检查服务器状态或日志 ⚠️
  ```

#### 节点5：日志记录

- **类型**：代码节点
- **代码**：
  ```javascript
  function main(input) {
    console.log('Scraping task completed:', input);
    return {
      status: 'completed',
      timestamp: new Date().toISOString()
    };
  }
  ```

### 3.3 保存并激活工作流

1. 点击右上角"保存"
2. 点击"发布"
3. 启用定时触发器

---

## 📱 第四步：配置飞书机器人通知

### 4.1 创建飞书机器人

1. 进入飞书群聊
2. 点击右上角"..." → "设置" → "群机器人"
3. 点击"添加机器人" → "自定义机器人"
4. 设置名称：公众号助手
5. 复制 Webhook 地址

### 4.2 在扣子中配置

在工作流的飞书通知节点中：
- **Webhook URL**：粘贴上面的地址
- **消息类型**：文本/卡片消息

---

## 🧪 第五步：测试整个流程

### 5.1 手动测试爬虫服务

```bash
# 使用 curl 测试
curl -X POST http://your-server-ip:5000/api/scrape \
  -H "X-API-Secret: your-secret-key-here" \
  -H "Content-Type: application/json"
```

检查：
- 是否返回成功响应
- 飞书表格中是否新增了文章记录
- 订阅源表格的状态是否更新

### 5.2 测试扣子工作流

1. 在工作流页面点击"运行"按钮
2. 观察每个节点的执行情况
3. 检查飞书群是否收到通知
4. 验证飞书表格数据

### 5.3 模拟定时任务

暂时修改 Cron 为 5 分钟后执行，观察是否自动触发。

---

## 📋 第六步：完整执行流程图

```
每天 00:00
    ↓
扣子定时触发器启动
    ↓
发送 HTTP POST 到爬虫服务器
    ↓
爬虫服务器接收请求
    ↓
从飞书读取订阅列表
    ↓
遍历每个启用的公众号
    ↓
调用公众号 API 获取文章列表
    ↓
解析每篇文章信息
    ↓
获取文章详细内容
    ↓
保存文章到飞书表格
    ↓
更新订阅源抓取状态
    ↓
返回结果给扣子
    ↓
扣子判断结果
    ↓
发送飞书通知（成功/失败）
    ↓
任务完成
```

---

## ⚙️ 核心技术细节

### 1. 公众号 Cookie 和 Token 获取方式

#### 方法一：手动获取（推荐初期使用）

1. 登录公众号后台：https://mp.weixin.qq.com/
2. F12 打开开发者工具
3. 进入"素材管理"页面
4. Network 标签找到 `appmsg?action=list_ex` 请求
5. 复制 Request Headers 中的：
   - Cookie（整个字符串）
   - token（在 URL 参数中）

#### 方法二：自动化获取（推荐长期使用）

使用 Selenium 模拟登录：

```python
from selenium import webdriver
from selenium.webdriver.common.by import By
import time

def auto_login_and_get_cookie():
    driver = webdriver.Chrome()
    driver.get('https://mp.weixin.qq.com/')
    
    # 等待扫码登录
    input('请扫码登录后按回车...')
    
    # 获取 Cookie
    cookies = driver.get_cookies()
    cookie_str = '; '.join([f"{c['name']}={c['value']}" for c in cookies])
    
    # 获取 token
    driver.get('https://mp.weixin.qq.com/cgi-bin/home?t=home/index')
    time.sleep(2)
    current_url = driver.current_url
    token = current_url.split('token=')[1].split('&')[0]
    
    print(f'Cookie: {cookie_str}')
    print(f'Token: {token}')
    
    driver.quit()
    return cookie_str, token
```

### 2. 公众号 biz 获取方式

有两种方法获取公众号的 biz 标识：

#### 方法一：通过搜狗微信搜索

1. 访问：https://weixin.sogou.com/
2. 搜索目标公众号
3. 点击进入公众号主页
4. 查看 URL，找到 `__biz=` 后面的值

示例：
```
https://mp.weixin.qq.com/profile?src=3&timestamp=xxx&ver=1&signature=xxx&__biz=MzA3MDM3NjE5Mg==
```

复制 `__biz=` 后面的值：`MzA3MDM3NjE5Mg==`

#### 方法二：通过公众号后台（如果你是管理员）

1. 登录公众号后台
2. 在左侧菜单随意打开一个页面
3. F12 查看 Network 请求
4. 找到包含 `fakeid` 参数的请求
5. `fakeid` 的值就是 biz

### 3. Cookie 过期处理机制

Cookie 通常 30 天过期，需要定期更新。实现自动检测和告警：

```python
def check_cookie_validity(scraper):
    """检查 Cookie 是否有效"""
    test_result = scraper.get_articles('test_biz', 1)
    
    if not test_result.get('success'):
        error_msg = test_result.get('error', '')
        
        # Cookie 失效的常见错误信息
        if 'ret' in error_msg or '登录' in error_msg:
            # 发送告警通知
            send_alert('Cookie 已过期，请更新！')
            return False
    
    return True
```

### 4. 防止重复抓取机制

在保存文章前检查是否已存在：

```python
def is_article_exists(feishu, article_url):
    """检查文章是否已存在"""
    records = feishu.get_records(
        Config.FEISHU_ARTICLE_TABLE_ID,
        filter_condition=f'原文链接 = "{article_url}"'
    )
    return len(records) > 0

# 在保存前调用
if not is_article_exists(feishu, article['link']):
    feishu.add_record(Config.FEISHU_ARTICLE_TABLE_ID, article_fields)
```

---

## 🔒 安全性建议

### 1. 敏感信息保护

- 使用环境变量存储 Cookie、Token、API 密钥
- 不要将 `.env` 文件提交到 Git
- 定期轮换 API 密钥

### 2. 服务器安全

```bash
# 设置防火墙
ufw allow 22/tcp
ufw allow 5000/tcp
ufw enable

# 只允许特定 IP 访问 API
# 在 Flask 中添加 IP 白名单检查
```

### 3. 限流保护

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/api/scrape', methods=['POST'])
@limiter.limit("10 per hour")
def scrape_articles():
    # ...
```

---

## 📊 监控和日志

### 1. 日志收集

所有操作记录到日志文件：
- `logs/scraper.log` - 主日志
- `logs/error.log` - 错误日志
- `logs/access.log` - 访问日志

### 2. 监控指标

建议监控：
- 每日抓取文章数量
- 抓取成功率
- API 响应时间
- Cookie 有效期

### 3. 飞书仪表盘

在飞书多维表格中创建仪表盘视图：
- 统计每日抓取数量（折线图）
- 各公众号文章占比（饼图）
- 失败率统计（柱状图）

---

## 🛠️ 故障排查指南

### 问题1：Cookie 失效

**症状**：返回 "登录失效" 或 "ret != 0"

**解决**：
1. 重新登录公众号后台获取新 Cookie
2. 更新 `.env` 文件
3. 重启 Flask 服务

### 问题2：抓取不到文章

**症状**：返回空列表

**排查**：
1. 检查 biz 是否正确
2. 检查公众号是否有新文章
3. 查看服务器日志详细错误

### 问题3：飞书表格写入失败

**症状**：文章未保存到表格

**排查**：
1. 检查飞书 Token 是否过期
2. 检查表格字段名是否匹配
3. 检查表格权限配置

### 问题4：定时任务未执行

**症状**：00:00 没有自动抓取

**排查**：
1. 检查扣子工作流是否启用
2. 检查 Cron 表达式是否正确
3. 查看扣子执行日志

---

## 📈 性能优化建议

### 1. 并发处理

使用线程池加速多账号抓取：

```python
from concurrent.futures import ThreadPoolExecutor
import time

def scrape_single_account(record):
    # 单个账号抓取逻辑
    pass

# 并发抓取
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(scrape_single_account, r) for r in source_records]
    
    for future in futures:
        try:
            result = future.result(timeout=60)
        except Exception as e:
            logger.error(f'抓取失败: {e}')
```

### 2. 缓存机制

缓存已抓取的文章链接，避免重复处理：

```python
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def is_article_cached(url):
    return redis_client.exists(f'article:{url}')

def cache_article(url):
    redis_client.setex(f'article:{url}', 86400 * 7, '1')  # 缓存7天
```

### 3. 增量抓取

只抓取上次时间之后的文章：

```python
def get_new_articles_since(biz, last_scrape_time):
    """获取指定时间后的新文章"""
    all_articles = scraper.get_articles(biz, 50)
    
    new_articles = []
    for article in all_articles:
        if article['create_time'] > last_scrape_time:
            new_articles.append(article)
    
    return new_articles
```

---

## 🎯 实施步骤总结

### 第一天：基础搭建

- [ ] 创建两个飞书多维表格
- [ ] 在订阅表中录入公众号信息（至少3个测试）
- [ ] 获取公众号 Cookie 和 Token
- [ ] 获取飞书 App ID 和 Secret

### 第二天：部署爬虫

- [ ] 购买/准备云服务器
- [ ] 部署 Python Flask 服务
- [ ] 配置环境变量
- [ ] 测试手动调用 API

### 第三天：接入扣子

- [ ] 创建扣子工作流
- [ ] 配置定时触发器
- [ ] 配置 HTTP 请求节点
- [ ] 配置飞书通知

### 第四天：测试优化

- [ ] 端到端测试完整流程
- [ ] 调整抓取频率和数量
- [ ] 优化错误处理
- [ ] 添加监控告警

### 第五天：正式上线

- [ ] 修改 Cron 为每天 00:00
- [ ] 启用工作流
- [ ] 观察第一次自动执行
- [ ] 记录问题并调整

---

## 💡 进阶功能扩展

### 1. 智能摘要生成

使用大模型为文章生成摘要：

```python
def generate_summary(content):
    """使用大模型生成摘要"""
    # 调用扣子或其他 LLM API
    prompt = f"请为以下文章生成200字摘要：\n\n{content[:2000]}"
    # ... 调用 API
    return summary
```

### 2. 关键词提取

自动提取文章关键词和标签：

```python
import jieba.analyse

def extract_keywords(content, topK=10):
    """提取关键词"""
    keywords = jieba.analyse.extract_tags(content, topK=topK)
    return ','.join(keywords)
```

### 3. 分类归档

根据内容自动分类：

```python
def classify_article(title, content):
    """文章分类"""
    categories = {
        '科技': ['人工智能', 'AI', '技术', '科技'],
        '经济': ['经济', '金融', '市场', '股票'],
        '社会': ['社会', '民生', '新闻', '事件']
    }
    
    for category, keywords in categories.items():
        if any(kw in title or kw in content for kw in keywords):
            return category
    
    return '其他'
```

### 4. 邮件推送

每日将文章摘要推送到邮箱：

```python
import smtplib
from email.mime.text import MIMEText

def send_daily_digest(articles):
    """发送每日文章摘要邮件"""
    html_content = '<h2>今日公众号文章</h2>'
    
    for article in articles:
        html_content += f'''
        <div style="margin: 20px 0; padding: 10px; border-left: 3px solid #1890ff;">
            <h3>{article['文章标题']}</h3>
            <p style="color: #666;">{article['公众号名称']} | {article['发布时间']}</p>
            <p>{article['文章摘要']}</p>
            <a href="{article['原文链接']}">阅读原文</a>
        </div>
        '''
    
    msg = MIMEText(html_content, 'html', 'utf-8')
    msg['Subject'] = f'每日文章摘要 - {datetime.now().strftime("%Y-%m-%d")}'
    msg['From'] = 'your@email.com'
    msg['To'] = 'user@email.com'
    
    # 发送邮件
    smtp = smtplib.SMTP('smtp.gmail.com', 587)
    smtp.starttls()
    smtp.login('your@email.com', 'password')
    smtp.send_message(msg)
    smtp.quit()
```

---

## 📚 参考资料

- 扣子官方文档：https://www.coze.cn/docs
- 飞书开放平台：https://open.feishu.cn/document/home/index
- Flask 文档：https://flask.palletsprojects.com/
- Python Requests：https://requests.readthedocs.io/

---

## ✅ 最终检查清单

### 环境准备
- [ ] 云服务器已准备
- [ ] Python 3.8+ 已安装
- [ ] 必要的依赖包已安装

### 飞书配置
- [ ] 订阅源表格已创建并填入数据
- [ ] 文章库表格已创建
- [ ] 飞书应用已创建并获取凭证
- [ ] 表格 ID 已记录

### 爬虫服务
- [ ] Flask 服务代码已部署
- [ ] Cookie 和 Token 已获取并配置
- [ ] API 接口测试通过
- [ ] Supervisor 守护进程已配置
- [ ] 日志文件可正常写入

### 扣子工作流
- [ ] 工作流已创建
- [ ] 定时触发器已配置（0 0 * * *）
- [ ] HTTP 请求节点已配置
- [ ] 飞书通知已配置
- [ ] 工作流已发布并启用

### 测试验证
- [ ] 手动触发工作流成功
- [ ] 飞书表格中有新数据
- [ ] 飞书群收到通知消息
- [ ] 日志记录正常

### 监控告警
- [ ] Cookie 过期告警已配置
- [ ] 抓取失败告警已配置
- [ ] 日志监控已设置

---

## 🎉 完成！

按照以上步骤，你将拥有一个完全自动化的公众号文章抓取系统：

✅ **每天凌晨 00:00 自动执行**  
✅ **自动抓取所有订阅公众号的最新文章**  
✅ **自动提取标题、摘要、封面、正文、链接**  
✅ **自动保存到飞书多维表格**  
✅ **自动发送执行结果通知**

系统将持续稳定运行，你只需要：
1. 定期（30天）更新一次 Cookie
2. 在飞书表格中管理订阅列表
3. 查看飞书表格中的文章内容

如有问题，随时查看日志或联系我！💪