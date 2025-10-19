# ✅ Render部署检查清单

## 📋 部署前准备

### 代码文件检查
- [ ] `app.py` - Flask主应用
- [ ] `scraper.py` - 爬虫逻辑
- [ ] `config.py` - 配置管理
- [ ] `requirements.txt` - Python依赖
- [ ] `Procfile` - 进程配置
- [ ] `runtime.txt` - Python版本
- [ ] `render.yaml` - Render配置

### 环境变量准备
- [ ] `WX_COOKIE` - 公众号Cookie
- [ ] `WX_TOKEN` - 公众号Token (2137131490)
- [ ] `FEISHU_APP_ID` - 飞书应用ID
- [ ] `FEISHU_APP_SECRET` - 飞书应用密钥
- [ ] `FEISHU_APP_TOKEN` - 飞书表格Token
- [ ] `FEISHU_SOURCE_TABLE_ID` - 订阅源表格ID
- [ ] `FEISHU_ARTICLE_TABLE_ID` - 文章库表格ID
- [ ] `API_SECRET_KEY` - API密钥 (render-production-key-2024)

## 🚀 部署步骤

### GitHub准备
- [ ] 创建GitHub仓库
- [ ] 上传所有代码文件
- [ ] 确保仓库为公开状态

### Render部署
- [ ] 注册Render账号
- [ ] 连接GitHub账号
- [ ] 创建Web服务
- [ ] 配置所有环境变量
- [ ] 启动部署

### 测试验证
- [ ] 健康检查：`https://wechat-scraper.onrender.com/health`
- [ ] Cookie检查：`https://wechat-scraper.onrender.com/api/check-cookie`
- [ ] 飞书连接：`https://wechat-scraper.onrender.com/api/test-feishu`
- [ ] 手动抓取：POST到`/api/scrape`

## ⚙️ 扣子工作流配置

### 触发器设置
- [ ] 创建定时触发器
- [ ] 设置Cron表达式：`0 0 * * *`
- [ ] 设置时区：Asia/Shanghai

### HTTP请求配置
- [ ] 方法：POST
- [ ] URL：`https://wechat-scraper.onrender.com/api/scrape`
- [ ] Headers：Content-Type和X-API-Secret
- [ ] Body：JSON格式

### 通知配置
- [ ] 成功通知模板
- [ ] 失败通知模板
- [ ] 飞书机器人配置

## 🔍 部署后检查

### 服务状态
- [ ] 服务正常运行
- [ ] 内存使用正常
- [ ] 响应时间正常

### 功能测试
- [ ] 手动触发抓取成功
- [ ] 飞书表格有新增数据
- [ ] 扣子工作流正常执行
- [ ] 通知消息正常发送

### 监控设置
- [ ] 日志监控正常
- [ ] 错误告警配置
- [ ] 性能指标监控

## 🎯 最终验证

- [ ] 系统每天00:00自动执行
- [ ] 文章成功保存到飞书表格
- [ ] 飞书群收到执行结果通知
- [ ] 错误处理机制正常
- [ ] 日志记录完整

## 📞 问题排查

如果遇到问题，请检查：
1. Zeabur控制台日志
2. 环境变量配置
3. 网络连接状态
4. 飞书权限设置
5. Cookie有效性

---

**部署完成后，您的公众号文章抓取系统将完全自动化运行！** 🎉

