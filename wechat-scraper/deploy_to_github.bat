@echo off
echo 🚀 开始部署到GitHub...

echo 📁 初始化Git仓库...
git init

echo 📝 添加所有文件...
git add .

echo 💾 提交代码...
git commit -m "Initial commit: WeChat scraper system for Render deployment"

echo 🔗 添加远程仓库...
git remote add origin https://github.com/shuidong007-web/wechat_scraper.git

echo 📤 推送到GitHub...
git branch -M main
git push -u origin main

echo ✅ 部署完成！
echo 📍 仓库地址: https://github.com/shuidong007-web/wechat_scraper
echo 🚀 现在可以在Render中部署了！

pause
