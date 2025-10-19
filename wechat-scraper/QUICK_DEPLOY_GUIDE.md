# 🚀 快速部署指南

由于PowerShell编码问题，请按照以下步骤手动执行Git操作：

## 📋 操作步骤

### 方法1：使用Git Bash（推荐）

1. **打开Git Bash**
   - 在项目文件夹中右键
   - 选择"Git Bash Here"

2. **执行以下命令**：
   ```bash
   git init
   git add .
   git commit -m "Initial commit: WeChat scraper system for Render deployment"
   git remote add origin https://github.com/shuidong007-web/wechat_scraper.git
   git branch -M main
   git push -u origin main
   ```

### 方法2：使用命令行

1. **打开命令提示符**
   - 按 `Win + R`
   - 输入 `cmd`
   - 按回车

2. **进入项目目录**：
   ```cmd
   cd "D:\github\公众号文章监控管理\wechat-scraper"
   ```

3. **执行Git命令**：
   ```cmd
   git init
   git add .
   git commit -m "Initial commit: WeChat scraper system for Render deployment"
   git remote add origin https://github.com/shuidong007-web/wechat_scraper.git
   git branch -M main
   git push -u origin main
   ```

### 方法3：使用GitHub Desktop

1. **下载GitHub Desktop**：https://desktop.github.com/
2. **安装并登录**
3. **添加本地仓库**：
   - 选择 `wechat-scraper` 文件夹
   - 发布到GitHub

## ✅ 验证成功

如果看到类似以下输出，说明成功：
```
Enumerating objects: XX, done.
Counting objects: 100% (XX/XX), done.
Delta compression using up to X threads
Compressing objects: 100% (XX/XX), done.
Writing objects: 100% (XX/XX), XX KiB | XX MiB/s, done.
Total XX (delta X), reused X (delta X), pack-reused X
remote: Resolving deltas: 100% (X/X), done.
To https://github.com/shuidong007-web/wechat_scraper.git
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

## 🚀 下一步：Render部署

GitHub部署完成后：

1. **访问Render**：https://render.com
2. **注册账号**：使用GitHub账号登录
3. **创建Web服务**：
   - 点击"New +"
   - 选择"Web Service"
   - 连接GitHub仓库：`wechat_scraper`
4. **配置服务**：
   - Name: `wechat-scraper`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
5. **配置环境变量**：按照部署指南配置
6. **启动部署**

## 📊 部署信息

**服务地址**：`https://wechat-scraper.onrender.com`
**API地址**：`https://wechat-scraper.onrender.com/api/scrape`
**API密钥**：`render-production-key-2024`

## 🔧 环境变量配置

在Render中需要配置：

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

## 📞 需要帮助？

如果遇到问题：
1. 确保Git已安装
2. 检查网络连接
3. 确认GitHub仓库权限
4. 查看错误信息

---

**按照以上步骤操作，您就可以成功部署到Render了！** 🎉
