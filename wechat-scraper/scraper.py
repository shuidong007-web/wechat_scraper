import requests
import time
import json
import logging
from bs4 import BeautifulSoup
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)

class WeChatScraper:
    def __init__(self):
        self.cookie = Config.WX_COOKIE
        self.token = Config.WX_TOKEN
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Cookie': self.cookie,
            'Referer': 'https://mp.weixin.qq.com/',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'X-Requested-With': 'XMLHttpRequest'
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
        
        for attempt in range(Config.RETRY_TIMES):
            try:
                logger.info(f'正在获取公众号 {biz} 的文章列表，尝试第 {attempt + 1} 次')
                
                response = requests.get(
                    url, 
                    headers=self.headers, 
                    params=params,
                    timeout=Config.REQUEST_TIMEOUT
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # 检查响应状态
                    base_resp = data.get('base_resp', {})
                    if base_resp.get('ret') == 0:
                        articles = []
                        app_msg_list = data.get('app_msg_list', [])
                        
                        logger.info(f'成功获取到 {len(app_msg_list)} 篇文章')
                        
                        for item in app_msg_list:
                            article = {
                                'title': item.get('title', ''),
                                'author': item.get('author', ''),
                                'digest': item.get('digest', ''),
                                'cover': item.get('cover', ''),
                                'link': item.get('link', ''),
                                'create_time': item.get('create_time', 0),
                                'update_time': item.get('update_time', 0),
                                'read_num': item.get('read_num', 0),
                                'like_num': item.get('like_num', 0)
                            }
                            articles.append(article)
                        
                        return {'success': True, 'articles': articles}
                    else:
                        error_msg = base_resp.get('err_msg', '未知错误')
                        logger.error(f'API返回错误: {error_msg}')
                        
                        # 检查是否是Cookie失效
                        if '登录' in error_msg or 'token' in error_msg.lower():
                            return {'success': False, 'error': 'Cookie或Token失效，请重新获取'}
                        else:
                            return {'success': False, 'error': f'API错误: {error_msg}'}
                else:
                    logger.error(f'HTTP请求失败: {response.status_code}')
                    if attempt < Config.RETRY_TIMES - 1:
                        time.sleep(2 ** attempt)  # 指数退避
                        continue
                    return {'success': False, 'error': f'HTTP {response.status_code}'}
                    
            except requests.exceptions.Timeout:
                logger.error(f'请求超时，尝试第 {attempt + 1} 次')
                if attempt < Config.RETRY_TIMES - 1:
                    time.sleep(2 ** attempt)
                    continue
                return {'success': False, 'error': '请求超时'}
                
            except Exception as e:
                logger.error(f'请求异常: {str(e)}')
                if attempt < Config.RETRY_TIMES - 1:
                    time.sleep(2 ** attempt)
                    continue
                return {'success': False, 'error': str(e)}
        
        return {'success': False, 'error': '重试次数已用完'}
    
    def get_article_content(self, url):
        """
        获取文章详细内容
        :param url: 文章链接
        :return: 文章HTML内容
        """
        for attempt in range(Config.RETRY_TIMES):
            try:
                logger.info(f'正在获取文章内容: {url}，尝试第 {attempt + 1} 次')
                
                response = requests.get(url, headers=self.headers, timeout=Config.REQUEST_TIMEOUT)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html5lib')
                    
                    # 提取文章正文
                    content_div = soup.find('div', {'id': 'js_content'})
                    if content_div:
                        # 清理HTML，保留基本格式
                        for script in content_div.find_all('script'):
                            script.decompose()
                        for style in content_div.find_all('style'):
                            style.decompose()
                        
                        return {'success': True, 'content': str(content_div)}
                    else:
                        logger.warning('无法找到文章正文内容')
                        return {'success': False, 'error': '无法提取文章内容'}
                else:
                    logger.error(f'获取文章内容失败: HTTP {response.status_code}')
                    if attempt < Config.RETRY_TIMES - 1:
                        time.sleep(2 ** attempt)
                        continue
                    return {'success': False, 'error': f'HTTP {response.status_code}'}
                    
            except Exception as e:
                logger.error(f'获取文章内容异常: {str(e)}')
                if attempt < Config.RETRY_TIMES - 1:
                    time.sleep(2 ** attempt)
                    continue
                return {'success': False, 'error': str(e)}
        
        return {'success': False, 'error': '重试次数已用完'}
    
    def check_cookie_validity(self):
        """
        检查Cookie是否有效
        :return: 是否有效
        """
        try:
            # 使用一个简单的请求测试Cookie
            test_url = 'https://mp.weixin.qq.com/cgi-bin/home'
            response = requests.get(test_url, headers=self.headers, timeout=10)
            
            if response.status_code == 200 and '登录' not in response.text:
                return True
            else:
                logger.warning('Cookie可能已失效')
                return False
        except Exception as e:
            logger.error(f'检查Cookie有效性失败: {str(e)}')
            return False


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
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    self.access_token = data.get('tenant_access_token')
                    self.token_expire_time = time.time() + data.get('expire', 7200) - 300
                    logger.info('成功获取飞书访问令牌')
                    return self.access_token
                else:
                    logger.error(f'获取飞书令牌失败: {data.get("msg")}')
                    return None
            else:
                logger.error(f'获取飞书令牌HTTP错误: {response.status_code}')
                return None
        except Exception as e:
            logger.error(f'获取飞书令牌异常: {str(e)}')
            return None
    
    def get_records(self, table_id, filter_condition=None, page_size=500):
        """
        查询飞书多维表格记录
        :param table_id: 表格ID
        :param filter_condition: 筛选条件
        :param page_size: 每页大小
        :return: 记录列表
        """
        token = self.get_tenant_access_token()
        if not token:
            return []
        
        url = f'https://open.feishu.cn/open-api/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/search'
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'page_size': page_size
        }
        if filter_condition:
            payload['filter'] = filter_condition
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    return data.get('data', {}).get('items', [])
                else:
                    logger.error(f'查询飞书记录失败: {data.get("msg")}')
                    return []
            else:
                logger.error(f'查询飞书记录HTTP错误: {response.status_code}')
                return []
        except Exception as e:
            logger.error(f'查询飞书记录异常: {str(e)}')
            return []
    
    def add_record(self, table_id, fields):
        """
        添加记录到飞书表格
        :param table_id: 表格ID
        :param fields: 字段数据
        :return: 是否成功
        """
        token = self.get_tenant_access_token()
        if not token:
            return False
        
        url = f'https://open.feishu.cn/open-api/bitable/v1/apps/{self.app_token}/tables/{table_id}/records'
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {'fields': fields}
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    return True
                else:
                    logger.error(f'添加飞书记录失败: {data.get("msg")}')
                    return False
            else:
                logger.error(f'添加飞书记录HTTP错误: {response.status_code}')
                return False
        except Exception as e:
            logger.error(f'添加飞书记录异常: {str(e)}')
            return False
    
    def update_record(self, table_id, record_id, fields):
        """更新记录"""
        token = self.get_tenant_access_token()
        if not token:
            return False
        
        url = f'https://open.feishu.cn/open-api/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/{record_id}'
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        payload = {'fields': fields}
        
        try:
            response = requests.put(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    return True
                else:
                    logger.error(f'更新飞书记录失败: {data.get("msg")}')
                    return False
            else:
                logger.error(f'更新飞书记录HTTP错误: {response.status_code}')
                return False
        except Exception as e:
            logger.error(f'更新飞书记录异常: {str(e)}')
            return False
    
    def is_article_exists(self, table_id, article_url):
        """
        检查文章是否已存在
        :param table_id: 表格ID
        :param article_url: 文章链接
        :return: 是否存在
        """
        filter_condition = f'原文链接 = "{article_url}"'
        records = self.get_records(table_id, filter_condition)
        return len(records) > 0
