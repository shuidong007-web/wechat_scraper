# 🚀 公众号文章抓取系统部署指南

## 📋 您的配置信息

根据您提供的信息，系统配置如下：

### 飞书配置
- **App ID**: `cli_a87e14d9e5745013`
- **App Secret**: `iG9R3KVfqY747OOUI3py4dSumDmiWO1B`
- **App Token**: `MICYbKdV2atXOKs7KAocWTBSn2e`
- **订阅源表格ID**: `tblt4Eg2KU5eysM7`
- **文章库表格ID**: `tblpNz5dRuSv6hCW`

### 公众号配置
- **Cookie**: 已配置
- **Token**: `2137131490`

## 🖥️ 部署选项

### 选项1：本地测试部署

如果您想在本地先测试：

1. **复制配置文件**：
   ```bash
   cp config_template.env .env
   ```

2. **启动服务**：
   ```bash
   python3 app.py
   ```

3. **测试API**：
   ```bash
   # 健康检查
   curl http://localhost:5000/health
   
   # 手动抓取测试
   curl -X POST http://localhost:5000/api/scrape \
     -H "X-API-Secret: wechat-scraper-2024-secure-key" \
     -H "Content-Type: application/json"
   ```

4. **扣子工作流配置**：
   - URL: `http://localhost:5000/api/scrape`
   - 密钥: `wechat-scraper-2024-secure-key`

### 选项2：云服务器部署

如果您有云服务器（推荐生产环境）：

1. **上传代码到服务器**：
   ```bash
   # 使用scp上传
   scp -r wechat-scraper/ root@your-server-ip:/root/
   
   # 或使用git
   git clone <your-repo>
   ```

2. **在服务器上部署**：
   ```bash
   ssh root@your-server-ip
   cd /root/wechat-scraper
   cp config_template.env .env
   chmod +x deploy.sh
   ./deploy.sh
   ```

3. **启动服务**：
   ```bash
   # 使用supervisor管理
   supervisorctl start wechat-scraper
   
   # 或直接运行
   python3 app.py
   ```

4. **扣子工作流配置**：
   - URL: `http://your-server-ip:5000/api/scrape`
   - 密钥: `wechat-scraper-2024-secure-key`

## 🔧 扣子工作流配置步骤

### 1. 创建定时触发器
- **触发器类型**: 定时触发
- **Cron表达式**: `0 0 * * *` (每天00:00)
- **时区**: Asia/Shanghai

### 2. 配置HTTP请求节点
- **方法**: POST
- **URL**: `http://您的服务器IP:5000/api/scrape`
- **Headers**:
  ```json
  {
    "Content-Type": "application/json",
    "X-API-Secret": "wechat-scraper-2024-secure-key"
  }
  ```
- **Body**:
  ```json
  {
    "trigger": "schedule",
    "timestamp": "{{$now}}"
  }
  ```

### 3. 配置飞书通知
- **成功通知**:
  ```
  ✅ 公众号文章抓取成功
  
  📊 统计信息：
  - 抓取文章数：{{http_response.total_scraped}}
  - 执行时间：{{http_response.timestamp}}
  - 成功账号：{{http_response.success_accounts}}
  
  请前往飞书表格查看详情 👉
  ```

- **失败通知**:
  ```
  ❌ 公众号文章抓取失败
  
  错误信息：{{http_response.error}}
  执行时间：{{$now}}
  
  请检查服务器状态或日志 ⚠️
  ```

## 🧪 测试步骤

### 1. 测试API连接
```bash
# 健康检查
curl http://your-server-ip:5000/health

# 检查Cookie
curl http://your-server-ip:5000/api/check-cookie

# 测试飞书连接
curl http://your-server-ip:5000/api/test-feishu
```

### 2. 测试抓取功能
```bash
curl -X POST http://your-server-ip:5000/api/scrape \
  -H "X-API-Secret: wechat-scraper-2024-secure-key" \
  -H "Content-Type: application/json"
```

### 3. 检查飞书表格
- 查看订阅源表格是否有数据
- 查看文章库表格是否新增文章

## ⚠️ 重要提醒

1. **服务器安全**：
   - 确保服务器防火墙开放5000端口
   - 建议只允许特定IP访问API

2. **Cookie有效期**：
   - 微信公众号Cookie通常30天过期
   - 需要定期更新Cookie和Token

3. **监控日志**：
   - 查看 `logs/scraper.log` 了解运行状态
   - 定期检查错误日志

## 🎯 下一步操作

1. **选择部署方式**（本地测试 或 云服务器）
2. **复制配置文件**：`cp config_template.env .env`
3. **启动服务**：`python3 app.py`
4. **测试API**：使用curl命令测试
5. **配置扣子工作流**：按照上述步骤配置
6. **设置定时任务**：启用每天00:00自动执行

## 📞 需要帮助？

如果遇到问题，请检查：
1. 配置文件是否正确
2. 网络连接是否正常
3. 飞书表格权限是否正确
4. 日志文件中的错误信息

配置完成后，系统将自动每天抓取您订阅的公众号文章！
