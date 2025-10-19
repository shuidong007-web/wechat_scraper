# PowerShell脚本：部署到GitHub
Write-Host "🚀 开始部署到GitHub..." -ForegroundColor Green

Write-Host "📁 初始化Git仓库..." -ForegroundColor Yellow
git init

Write-Host "📝 添加所有文件..." -ForegroundColor Yellow
git add .

Write-Host "💾 提交代码..." -ForegroundColor Yellow
git commit -m "Initial commit: WeChat scraper system for Zeabur deployment"

Write-Host "🔗 添加远程仓库..." -ForegroundColor Yellow
git remote add origin https://github.com/shuidong007-web/wechat_scraper.git

Write-Host "📤 推送到GitHub..." -ForegroundColor Yellow
git branch -M main
git push -u origin main

Write-Host "✅ 部署完成！" -ForegroundColor Green
Write-Host "📍 仓库地址: https://github.com/shuidong007-web/wechat_scraper" -ForegroundColor Cyan
Write-Host "🚀 现在可以在Zeabur中部署了！" -ForegroundColor Cyan

Read-Host "按回车键继续..."
