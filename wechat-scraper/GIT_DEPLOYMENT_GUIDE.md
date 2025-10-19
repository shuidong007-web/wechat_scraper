# 📤 GitHub部署操作指南

## 🎯 目标
将公众号文章抓取系统代码推送到GitHub仓库，为Render部署做准备。

## 📋 仓库信息
- **仓库地址**: https://github.com/shuidong007-web/wechat_scraper
- **分支**: main
- **状态**: 公开仓库

## 🚀 部署步骤

### 方法1：使用批处理文件（推荐）

1. **双击运行**：
   ```
   deploy_to_github.bat
   ```

2. **等待完成**：脚本会自动执行所有Git操作

### 方法2：使用PowerShell脚本

1. **右键点击** `deploy_to_github.ps1`
2. **选择** "使用PowerShell运行"
3. **等待完成**

### 方法3：手动执行命令

在项目目录中打开命令行，依次执行：

```bash
# 1. 初始化Git仓库
git init

# 2. 添加所有文件
git add .

# 3. 提交代码
git commit -m "Initial commit: WeChat scraper system for Render deployment"

# 4. 添加远程仓库
git remote add origin https://github.com/shuidong007-web/wechat_scraper.git

# 5. 推送到GitHub
git branch -M main
git push -u origin main
```

## 📁 项目文件结构

部署后的GitHub仓库将包含：

```
wechat_scraper/
├── app.py                      # Flask主应用
├── scraper.py                  # 爬虫逻辑
├── config.py                   # 配置管理
├── requirements.txt            # Python依赖
├── Procfile                    # 进程配置
├── runtime.txt                 # Python版本
├── render.yaml                # Render配置
├── deploy_to_github.bat       # 批处理部署脚本
├── deploy_to_github.ps1       # PowerShell部署脚本
├── RENDER_DEPLOYMENT_GUIDE.md # Render部署指南
├── DEPLOYMENT_CHECKLIST.md    # 部署检查清单
├── GIT_DEPLOYMENT_GUIDE.md    # Git部署指南
└── README.md                  # 项目说明
```

## 🔧 环境变量配置

在Zeabur部署时，需要配置以下环境变量：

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

## 🧪 验证部署

部署完成后，请验证：

1. **访问仓库**：https://github.com/shuidong007-web/wechat_scraper
2. **检查文件**：确认所有文件都已上传
3. **检查提交**：确认有初始提交记录

## 🚀 下一步：Render部署

GitHub部署完成后，下一步：

1. **访问Render**：https://render.com
2. **注册账号**：使用GitHub账号登录
3. **创建Web服务**：选择您的GitHub仓库
4. **配置环境变量**：按照上表配置
5. **部署服务**：启动部署

## 🔍 故障排查

### 问题1：Git命令不识别
**解决**：确保已安装Git，或使用GitHub Desktop

### 问题2：权限错误
**解决**：确保有仓库的写入权限

### 问题3：网络连接问题
**解决**：检查网络连接，或使用VPN

### 问题4：文件编码问题
**解决**：确保文件使用UTF-8编码

## 📞 技术支持

如遇问题，请检查：
1. Git是否正确安装
2. 网络连接是否正常
3. GitHub账号权限
4. 文件路径是否正确

---

**部署完成后，您就可以在Render中部署您的公众号文章抓取系统了！** 🎉
