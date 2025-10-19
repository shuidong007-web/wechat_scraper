# 🚀 Render部署指南 - 公众号文章抓取系统

## 📋 部署概览

本指南将帮助您在Render平台上部署公众号文章自动抓取系统，实现完全自动化的文章监控。

## 🎯 部署架构

```
GitHub仓库 → Render平台 → 自动部署 → 在线服务
     ↓
扣子工作流 → HTTP API → 抓取服务 → 飞书表格
```

## 📦 准备工作

### 1. 确保项目文件完整

检查以下文件是否存在于`wechat-scraper`目录中：

```
wechat-scraper/
├── app.py              # Flask主应用
├── scraper.py          # 爬虫逻辑
├── config.py           # 配置管理
├── requirements.txt    # Python依赖
├── Procfile           # 进程配置
├── runtime.txt        # Python版本
├── render.yaml        # Render配置
└── README.md          # 说明文档
```

### 2. 准备环境变量

您需要准备以下环境变量：

```env
# 公众号配置
WX_COOKIE=your_cookie_here
WX_TOKEN=your_token_here

# 飞书配置
FEISHU_APP_ID=cli_a87e14d9e5745013
FEISHU_APP_SECRET=iG9R3KVfqY747OOUI3py4dSumDmiWO1B
FEISHU_APP_TOKEN=MICYbKdV2atXOKs7KAocWTBSn2e
FEISHU_SOURCE_TABLE_ID=tblt4Eg2KU5eysM7
FEISHU_ARTICLE_TABLE_ID=tblpNz5dRuSv6hCW

# API密钥
API_SECRET_KEY=render-production-key-2024

# 其他配置
MAX_ARTICLES_PER_ACCOUNT=10
REQUEST_TIMEOUT=30
RETRY_TIMES=3
LOG_LEVEL=INFO
```

## 🚀 部署步骤

### 步骤1：创建GitHub仓库

1. **登录GitHub**：https://github.com
2. **创建新仓库**：
   - 仓库名：`wechat_scraper`
   - 设为公开（Public）
   - 添加README文件

3. **上传代码**：
   ```bash
   git init
   git add .
   git commit -m "Initial commit: WeChat scraper system for Render deployment"
   git branch -M main
   git remote add origin https://github.com/shuidong007-web/wechat_scraper.git
   git push -u origin main
   ```

### 步骤2：注册Render账号

1. **访问Render**：https://render.com
2. **注册账号**：使用GitHub账号登录
3. **连接GitHub**：授权Render访问您的仓库

### 步骤3：创建新Web服务

1. **点击"New +"**
2. **选择"Web Service"**
3. **连接GitHub仓库**：选择`wechat_scraper`
4. **配置服务**：
   - **Name**: `wechat-scraper`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Port**: `10000`（Render自动设置）

### 步骤4：配置环境变量

在Render服务设置中：

1. **进入"Environment"标签**
2. **添加以下变量**：

| 变量名 | 值 | 说明 |
|--------|-----|------|
| `WX_COOKIE` | 您的Cookie | 公众号Cookie |
| `WX_TOKEN` | 2137131490 | 公众号Token |
| `FEISHU_APP_ID` | cli_a87e14d9e5745013 | 飞书应用ID |
| `FEISHU_APP_SECRET` | iG9R3KVfqY747OOUI3py4dSumDmiWO1B | 飞书应用密钥 |
| `FEISHU_APP_TOKEN` | MICYbKdV2atXOKs7KAocWTBSn2e | 飞书表格Token |
| `FEISHU_SOURCE_TABLE_ID` | tblt4Eg2KU5eysM7 | 订阅源表格ID |
| `FEISHU_ARTICLE_TABLE_ID` | tblpNz5dRuSv6hCW | 文章库表格ID |
| `API_SECRET_KEY` | render-production-key-2024 | API密钥 |
| `MAX_ARTICLES_PER_ACCOUNT` | 10 | 每账号最大文章数 |
| `REQUEST_TIMEOUT` | 30 | 请求超时时间 |
| `RETRY_TIMES` | 3 | 重试次数 |
| `LOG_LEVEL` | INFO | 日志级别 |

### 步骤5：部署服务

1. **点击"Create Web Service"**
2. **等待构建完成**（通常需要2-5分钟）
3. **检查部署日志**

### 步骤6：获取部署URL

部署完成后，您将获得：
- **服务URL**：`https://wechat-scraper.onrender.com`
- **API地址**：`https://wechat-scraper.onrender.com/api/scrape`
- **健康检查**：`https://wechat-scraper.onrender.com/health`

## 🧪 测试部署

### 1. 健康检查

```bash
curl https://wechat-scraper.onrender.com/health
```

**预期返回**：
```json
{
  "status": "ok",
  "time": "2024-01-01T12:00:00",
  "version": "1.0.0"
}
```

### 2. 检查Cookie

```bash
curl https://wechat-scraper.onrender.com/api/check-cookie
```

### 3. 测试飞书连接

```bash
curl https://wechat-scraper.onrender.com/api/test-feishu
```

### 4. 手动抓取测试

```bash
curl -X POST https://wechat-scraper.onrender.com/api/scrape \
  -H "X-API-Secret: render-production-key-2024" \
  -H "Content-Type: application/json"
```

## ⚙️ 扣子工作流配置

### 1. 创建定时触发器

- **触发器类型**：定时触发
- **Cron表达式**：`0 0 * * *`（每天00:00）
- **时区**：Asia/Shanghai

### 2. 配置HTTP请求节点

- **方法**：POST
- **URL**：`https://wechat-scraper.onrender.com/api/scrape`
- **Headers**：
  ```json
  {
    "Content-Type": "application/json",
    "X-API-Secret": "render-production-key-2024"
  }
  ```
- **Body**：
  ```json
  {
    "trigger": "schedule",
    "timestamp": "{{$now}}"
  }
  ```

### 3. 配置飞书通知

**成功通知**：
```
✅ 公众号文章抓取成功

📊 统计信息：
- 抓取文章数：{{http_response.total_scraped}}
- 执行时间：{{http_response.timestamp}}
- 成功账号：{{http_response.success_accounts}}

请前往飞书表格查看详情 👉
```

**失败通知**：
```
❌ 公众号文章抓取失败

错误信息：{{http_response.error}}
执行时间：{{$now}}

请检查服务器状态或日志 ⚠️
```

## 📊 监控和维护

### 1. 查看日志

在Render控制台中：
1. 进入服务页面
2. 点击"Logs"标签
3. 查看实时日志

### 2. 监控指标

- **部署状态**：检查服务是否正常运行
- **内存使用**：监控资源消耗
- **响应时间**：检查API性能

### 3. 定期维护

- **Cookie更新**：每30天更新一次Cookie
- **日志清理**：定期检查日志文件大小
- **性能优化**：根据使用情况调整配置

## 🔧 故障排查

### 问题1：部署失败

**症状**：构建失败或启动失败

**排查步骤**：
1. 检查`requirements.txt`是否正确
2. 查看构建日志中的错误信息
3. 确认Python版本兼容性

### 问题2：环境变量错误

**症状**：服务启动但API返回错误

**排查步骤**：
1. 检查所有环境变量是否正确设置
2. 确认变量名和值没有多余空格
3. 验证敏感信息是否正确

### 问题3：API调用失败

**症状**：扣子工作流调用API失败

**排查步骤**：
1. 检查API URL是否正确
2. 确认API密钥是否匹配
3. 查看Render日志中的错误信息

### 问题4：Cookie失效

**症状**：抓取返回"Cookie失效"错误

**解决步骤**：
1. 重新登录微信公众号后台
2. 获取新的Cookie和Token
3. 在Render中更新环境变量
4. 重启服务

## 💡 优化建议

### 1. 性能优化

- **并发限制**：根据Render资源限制调整并发数
- **缓存机制**：考虑添加Redis缓存
- **请求频率**：避免过于频繁的API调用

### 2. 安全优化

- **API密钥**：定期轮换API密钥
- **访问控制**：限制API访问来源
- **日志安全**：避免在日志中记录敏感信息

### 3. 成本优化

- **资源使用**：监控内存和CPU使用率
- **请求优化**：减少不必要的API调用
- **存储优化**：定期清理日志文件

## 🎉 部署完成

部署成功后，您的系统将：

✅ **自动运行**：每天00:00自动抓取文章  
✅ **高可用性**：Render提供稳定的云服务  
✅ **易于维护**：通过控制台管理服务  
✅ **成本可控**：免费额度充足，成本透明  

## 📞 技术支持

如遇问题，请检查：
1. Render控制台中的日志信息
2. 环境变量配置是否正确
3. 网络连接是否正常
4. 飞书表格权限是否正确

## 🔄 更新部署

当代码更新时：
1. 推送代码到GitHub
2. Render会自动检测并重新部署
3. 检查部署状态和日志
4. 测试新功能是否正常

---

**恭喜！您的公众号文章抓取系统已成功部署到Render！** 🎉
