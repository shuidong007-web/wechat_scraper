# 公众号文章自动抓取系统

## 🎯 功能特性

- ✅ 自动抓取订阅公众号的最新文章
- ✅ 提取文章标题、摘要、封面、正文、链接
- ✅ 自动保存到飞书多维表格
- ✅ 支持定时任务（通过扣子工作流）
- ✅ 防重复抓取机制
- ✅ 完整的错误处理和日志记录
- ✅ 并发抓取提升效率

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <your-repo>
cd wechat-scraper

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制配置文件
cp env.example .env

# 编辑配置文件
nano .env
```

**必须配置的项目：**
- `WX_COOKIE`: 微信公众号后台Cookie
- `WX_TOKEN`: 微信公众号后台Token
- `FEISHU_APP_ID`: 飞书应用ID
- `FEISHU_APP_SECRET`: 飞书应用密钥
- `FEISHU_APP_TOKEN`: 飞书多维表格Token
- `FEISHU_SOURCE_TABLE_ID`: 订阅源表格ID
- `FEISHU_ARTICLE_TABLE_ID`: 文章库表格ID
- `API_SECRET_KEY`: API访问密钥

### 3. 启动服务

```bash
# 开发环境
python3 app.py

# 生产环境（使用部署脚本）
chmod +x deploy.sh
./deploy.sh
```

### 4. 测试API

```bash
# 健康检查
curl http://localhost:5000/health

# 检查Cookie有效性
curl http://localhost:5000/api/check-cookie

# 测试飞书连接
curl http://localhost:5000/api/test-feishu

# 手动触发抓取
curl -X POST http://localhost:5000/api/scrape \
  -H "X-API-Secret: your-secret-key" \
  -H "Content-Type: application/json"
```

## 📊 飞书表格配置

### 订阅源表格字段
| 字段名 | 类型 | 说明 |
|--------|------|------|
| 公众号名称 | 文本 | 公众号显示名称 |
| 公众号biz | 文本 | 公众号唯一标识 |
| 启用状态 | 单选 | 是/否 |
| 最后抓取时间 | 日期 | 记录最后成功抓取时间 |
| 抓取状态 | 单选 | 成功/失败/等待中 |

### 文章库表格字段
| 字段名 | 类型 | 说明 |
|--------|------|------|
| 文章标题 | 文本 | 完整标题 |
| 公众号名称 | 文本 | 来源公众号 |
| 作者 | 文本 | 文章作者 |
| 文章摘要 | 多行文本 | 文章描述/导语 |
| 封面图URL | URL | 封面图片链接 |
| 文章正文 | 多行文本 | HTML格式正文 |
| 原文链接 | URL | 公众号文章链接 |
| 发布时间 | 日期 | 文章发布时间 |
| 抓取时间 | 日期 | 系统抓取时间 |
| 阅读数 | 数字 | 阅读量 |
| 点赞数 | 数字 | 在看数 |
| 文章状态 | 单选 | 已读/未读/已归档 |

## 🔧 获取必要信息

### 1. 获取公众号Cookie和Token

1. 登录微信公众平台：https://mp.weixin.qq.com/
2. 打开浏览器开发者工具（F12）
3. 进入"素材管理"页面
4. 在Network中找到任意请求
5. 复制Cookie和token值

### 2. 获取公众号biz

1. 访问搜狗微信：https://weixin.sogou.com/
2. 搜索目标公众号
3. 点击进入公众号主页
4. 查看URL中的`__biz=`后面的值

### 3. 获取飞书配置

1. 创建飞书应用：https://open.feishu.cn/
2. 获取App ID和App Secret
3. 创建多维表格，获取App Token和Table ID

## ⚙️ 扣子工作流配置

### 1. 创建定时触发器
- Cron表达式：`0 0 * * *`（每天00:00）
- 时区：Asia/Shanghai

### 2. 配置HTTP请求节点
- 方法：POST
- URL：`http://your-server:5000/api/scrape`
- Headers：
  ```json
  {
    "Content-Type": "application/json",
    "X-API-Secret": "your-secret-key"
  }
  ```

### 3. 配置飞书通知
- 成功时发送统计信息
- 失败时发送错误信息

## 📈 监控和维护

### 1. 日志文件
- `logs/scraper.log` - 主日志
- `/var/log/wechat-scraper.out.log` - 标准输出
- `/var/log/wechat-scraper.err.log` - 错误日志

### 2. 定期维护
- **Cookie更新**：每30天更新一次Cookie和Token
- **日志清理**：定期清理旧日志文件
- **监控检查**：定期检查服务状态

### 3. 故障排查
- 检查Cookie是否过期
- 检查飞书Token是否有效
- 查看日志文件定位问题

## 🔒 安全建议

1. **保护敏感信息**：不要将`.env`文件提交到Git
2. **API密钥轮换**：定期更换API密钥
3. **服务器安全**：配置防火墙，限制访问IP
4. **限流保护**：已内置请求频率限制

## 📞 技术支持

如有问题，请检查：
1. 日志文件中的错误信息
2. 配置文件是否正确
3. 网络连接是否正常
4. 飞书表格权限是否正确

## 🎉 完成！

配置完成后，系统将：
- 每天凌晨00:00自动执行抓取
- 自动抓取所有启用的公众号
- 自动保存文章到飞书表格
- 自动发送执行结果通知

你只需要定期更新Cookie即可！
