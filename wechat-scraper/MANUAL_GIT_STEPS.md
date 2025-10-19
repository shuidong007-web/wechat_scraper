# 🔧 手动Git操作步骤

由于PowerShell编码问题，请手动执行以下Git命令：

## 📋 操作步骤

### 1. 打开命令行
- 按 `Win + R`
- 输入 `cmd` 或 `powershell`
- 按回车

### 2. 进入项目目录
```bash
cd "D:\github\公众号文章监控管理\wechat-scraper"
```

### 3. 初始化Git仓库
```bash
git init
```

### 4. 添加所有文件
```bash
git add .
```

### 5. 提交代码
```bash
git commit -m "Initial commit: WeChat scraper system for Render deployment"
```

### 6. 添加远程仓库
```bash
git remote add origin https://github.com/shuidong007-web/wechat_scraper.git
```

### 7. 推送到GitHub
```bash
git branch -M main
git push -u origin main
```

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

## 🚀 下一步

GitHub部署完成后：
1. 访问 https://render.com
2. 注册账号并连接GitHub
3. 选择您的仓库进行部署
4. 配置环境变量
5. 启动部署

## 📞 需要帮助？

如果遇到问题：
1. 确保Git已安装
2. 检查网络连接
3. 确认GitHub仓库权限
4. 查看错误信息
