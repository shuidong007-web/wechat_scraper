# 🏠 本地测试指南

## 🎯 本地测试配置

### 📍 服务地址
- **本地地址**: `http://localhost:5000`
- **API密钥**: `local-test-2024-key`

### 🔧 快速启动

1. **安装依赖**:
   ```bash
   pip install -r requirements.txt
   ```

2. **启动服务**:
   ```bash
   python3 start_local.py
   ```

3. **或手动启动**:
   ```bash
   cp local.env .env
   python3 app.py
   ```

## 🧪 测试步骤

### 1. 基础连接测试

```bash
# 健康检查
curl http://localhost:5000/health

# 预期返回:
# {"status":"ok","time":"2024-01-01T12:00:00","version":"1.0.0"}
```

### 2. 配置检查

```bash
# 检查Cookie有效性
curl http://localhost:5000/api/check-cookie

# 测试飞书连接
curl http://localhost:5000/api/test-feishu

# 获取统计信息
curl http://localhost:5000/api/stats
```

### 3. 抓取测试

```bash
# 手动触发抓取
curl -X POST http://localhost:5000/api/scrape \
  -H "X-API-Secret: local-test-2024-key" \
  -H "Content-Type: application/json"
```

### 4. 完整测试

```bash
# 运行完整测试套件
python3 test_api.py
```

## 📊 预期结果

### 健康检查成功
```json
{
  "status": "ok",
  "time": "2024-01-01T12:00:00",
  "version": "1.0.0"
}
```

### Cookie检查成功
```json
{
  "success": true,
  "cookie_valid": true,
  "timestamp": "2024-01-01T12:00:00"
}
```

### 飞书连接成功
```json
{
  "success": true,
  "record_count": 5,
  "timestamp": "2024-01-01T12:00:00"
}
```

### 抓取成功
```json
{
  "success": true,
  "total_scraped": 15,
  "success_accounts": ["人民日报", "新华社"],
  "failed_accounts": [],
  "duration_seconds": 45.2,
  "timestamp": "2024-01-01T12:00:00"
}
```

## 🔍 故障排查

### 问题1: 服务启动失败
**症状**: `ModuleNotFoundError` 或 `ImportError`

**解决**:
```bash
pip install -r requirements.txt
```

### 问题2: 配置文件错误
**症状**: `KeyError` 或配置相关错误

**解决**:
```bash
cp local.env .env
# 检查 .env 文件内容是否正确
```

### 问题3: Cookie失效
**症状**: `cookie_valid: false`

**解决**:
1. 重新登录微信公众号后台
2. 获取新的Cookie和Token
3. 更新 `.env` 文件

### 问题4: 飞书连接失败
**症状**: `record_count: 0` 或连接错误

**解决**:
1. 检查飞书应用权限
2. 确认表格ID是否正确
3. 检查网络连接

## 📝 日志查看

```bash
# 查看实时日志
tail -f logs/scraper.log

# 查看错误日志
grep ERROR logs/scraper.log
```

## 🎯 下一步

本地测试成功后，您可以：

1. **部署到云服务器**
2. **配置扣子工作流**
3. **设置定时任务**

## 📞 需要帮助？

如果遇到问题，请检查：
1. 配置文件是否正确
2. 网络连接是否正常
3. 飞书表格权限是否正确
4. 日志文件中的错误信息

测试成功后，系统将能够：
- ✅ 自动抓取订阅的公众号文章
- ✅ 保存到飞书表格
- ✅ 提供完整的API接口
