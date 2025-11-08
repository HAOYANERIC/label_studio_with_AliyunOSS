# Label Studio OSS 集成脚本

本目录包含用于配置、测试和维护 Label Studio 与阿里云 OSS 集成的脚本。

---

## 📋 脚本分类

### 🔧 修补脚本

这些脚本用于修补 Label Studio 源码以支持阿里云 OSS。

#### `patch_label_studio.sh`
修补 Label Studio 支持虚拟托管样式访问。

**用途**：解决 403 SecondLevelDomainForbidden 错误

**使用方法**：
```bash
bash patch_label_studio.sh
sudo docker restart label-studio-app
```

**原理**：修改 `/label-studio/label_studio/io_storages/s3/utils.py`，添加 `addressing_style` 配置。

---

#### `fix_aliyuncs_domain.sh`
修复阿里云域名验证错误。

**用途**：解决 "Debugging info is not available for s3 endpoints on domain: aliyuncs.com" 错误

**使用方法**：
```bash
bash fix_aliyuncs_domain.sh
sudo docker restart label-studio-app
```

**原理**：注释掉源码中对 `aliyuncs.com` 域名的严格验证。

---

#### `setup_oss_cors.sh`
通过 REST API 自动配置 OSS CORS 规则。

**用途**：自动化配置 CORS，无需手动登录控制台

**使用方法**：
```bash
# 设置环境变量
export OSS_ACCESS_KEY_ID="your-access-key"
export OSS_ACCESS_KEY_SECRET="your-secret-key"
export OSS_BUCKET_NAME="your-bucket"
export OSS_ENDPOINT="oss-cn-region.aliyuncs.com"

# 运行脚本
bash setup_oss_cors.sh
```

**注意**：需要提供有效的 OSS 凭证。

---

### 🧪 测试脚本

这些脚本用于测试 OSS 连接和诊断问题。

#### `test_with_virtual_host.py`
测试虚拟托管样式的 OSS 连接。

**用途**：验证 boto3 是否能正确连接到阿里云 OSS

**使用方法**：
```bash
python3 test_with_virtual_host.py
```

**预期输出**：
```
✅ 成功连接到 OSS bucket
✅ 找到 X 个对象
列出前 10 个对象:
  - file1.jpg (size bytes)
  - file2.jpg (size bytes)
```

---

#### `diagnose_oss_permissions.py`
诊断 RAM 用户的 OSS 权限。

**用途**：检查 AccessKey 是否有足够的权限

**使用方法**：
```bash
python3 diagnose_oss_permissions.py
```

**输出**：
- 列举对象权限：✅/❌
- 获取对象权限：✅/❌
- 生成签名 URL 权限：✅/❌

---

#### `test_endpoint_format.py`
测试不同的 OSS 端点 URL 格式。

**用途**：调试端点配置问题

**使用方法**：
```bash
python3 test_endpoint_format.py
```

---

### 🔍 运维脚本

这些脚本用于日常运维和监控。

#### `verify_fix.sh`
验证修补是否成功应用。

**用途**：检查修补脚本是否正确修改了源码

**使用方法**：
```bash
bash verify_fix.sh
```

**输出**：
```
✅ 环境变量配置正确
✅ 虚拟托管样式修补已应用
✅ 域名验证修补已应用
```

---

#### `monitor_sync.sh`
实时监控云存储同步状态。

**用途**：在同步大量文件时监控进度

**使用方法**：
```bash
bash monitor_sync.sh
```

**输出**：实时显示任务数量变化

**退出**：按 Ctrl+C

---

#### `fix_storage_use_blob_urls.sh`
批量检查和修复云存储的 `use_blob_urls` 配置。

**用途**：修复图片/音频文件无法导入的问题（错误提示：文件不是 JSON/JSONL/Parquet）

**使用方法**：
```bash
bash fix_storage_use_blob_urls.sh
```

**功能**：
- 自动检查所有云存储配置
- 识别 `use_blob_urls = false` 的配置
- 交互式批量修复
- 验证修复结果

**输出示例**：
```
⚠ 发现 2 个配置的 use_blob_urls = false
是否将这些配置的 use_blob_urls 修改为 true？(y/n)
✓ 修复完成！
```

**相关文档**：[TROUBLESHOOTING_JPG_IMPORT.md](../docs/TROUBLESHOOTING_JPG_IMPORT.md)

---

## 🎯 常见使用场景

### 场景 1: 初次配置

```bash
cd /home/ecs-user/label-studio-deploy/scripts

# 1. 应用修补
bash patch_label_studio.sh
bash fix_aliyuncs_domain.sh

# 2. 重启服务
sudo docker restart label-studio-app

# 3. 验证修补
bash verify_fix.sh

# 4. 测试连接
python3 test_with_virtual_host.py
```

---

### 场景 2: 排查连接问题

```bash
cd /home/ecs-user/label-studio-deploy/scripts

# 1. 测试基本连接
python3 test_with_virtual_host.py

# 2. 诊断权限
python3 diagnose_oss_permissions.py

# 3. 验证配置
bash verify_fix.sh

# 4. 查看日志
sudo docker logs label-studio-app --tail 100
```

---

### 场景 3: 配置 CORS

```bash
cd /home/ecs-user/label-studio-deploy/scripts

# 方法 1: 自动配置（需要凭证）
export OSS_ACCESS_KEY_ID="LTAI..."
export OSS_ACCESS_KEY_SECRET="..."
bash setup_oss_cors.sh

# 方法 2: 手动配置
# 参考: ../docs/OSS_CORS配置指南.md
```

---

### 场景 4: 监控同步

```bash
cd /home/ecs-user/label-studio-deploy/scripts

# 启动监控
bash monitor_sync.sh

# 在另一个终端查看详细日志
sudo docker logs label-studio-app -f
```

---

### 场景 5: 修复图片导入失败

```bash
cd /home/ecs-user/label-studio-deploy/scripts

# 1. 运行修复脚本
bash fix_storage_use_blob_urls.sh

# 2. 在 Label Studio UI 中重新同步存储
# Settings → Cloud Storage → Sync Storage

# 3. 验证任务是否正常导入
```

---

## ⚠️ 注意事项

### 修补脚本

- ⚠️ 修补脚本会修改容器内的源码
- ⚠️ 容器重建后需要重新运行修补脚本
- ✅ 修补前会自动备份原始文件
- ✅ 修补是幂等的，可以多次运行

### 测试脚本

- 📝 测试脚本不会修改任何配置
- 📝 测试脚本需要 boto3 库：`pip3 install boto3`
- 📝 部分脚本需要环境变量或配置文件

### 运维脚本

- 🔄 运维脚本可以随时运行
- 🔄 monitor_sync.sh 会持续运行直到手动停止

---

## 🔐 安全提示

- ⚠️ 不要在脚本中硬编码 AccessKey
- ⚠️ 使用环境变量传递敏感信息
- ⚠️ 定期轮换 AccessKey
- ⚠️ 使用 RAM 子账号而非主账号
- ⚠️ 限制 RAM 用户权限为最小必需权限

---

## 📖 相关文档

- [OSS集成完整指南](../docs/OSS集成完整指南.md) - 了解脚本的背景和原理
- [快速参考](../docs/快速参考.md) - 常用命令速查
- [文档索引](../docs/文档索引.md) - 完整的文档导航

---

## 🐛 故障排查

### 脚本执行失败

1. **检查权限**
   ```bash
   chmod +x *.sh
   ```

2. **检查 Docker**
   ```bash
   sudo docker ps | grep label-studio
   ```

3. **查看详细错误**
   - 在脚本中添加 `set -x` 启用调试模式

### Python 脚本报错

1. **检查依赖**
   ```bash
   pip3 install boto3
   ```

2. **检查 Python 版本**
   ```bash
   python3 --version  # 需要 3.6+
   ```

---

## 💡 自定义脚本

如果需要自定义脚本，请：

1. 复制现有脚本作为模板
2. 修改配置参数
3. 测试后再应用到生产环境
4. 添加适当的注释和文档

---

**维护**: DevOps Team  
**更新**: 2025-11-06  
**版本**: 1.0

