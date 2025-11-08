# 配置指南

本文档说明如何配置 Label Studio 部署所需的敏感信息。

## ⚠️ 重要提示

为了安全起见，本仓库中的敏感信息已被替换为占位符。在部署前，您需要将这些占位符替换为实际的配置值。

---

## 📝 需要配置的文件

### 1. `docker-compose.yml`

需要替换以下占位符：

```yaml
# PostgreSQL 数据库密码
POSTGRES_PASSWORD: your_secure_password_here  # 请修改为安全的密码

# Label Studio 数据库连接
POSTGRE_PASSWORD: your_secure_password_here  # 请修改为安全的密码（需与上面一致）

# Label Studio 主机地址
LABEL_STUDIO_HOST: http://your-server-ip-or-domain  # 请修改为您的服务器 IP 或域名
```

**建议**：
- 使用强密码（至少 16 位，包含大小写字母、数字和特殊字符）
- 两处密码必须保持一致
- 如果使用域名，确保已正确配置 DNS

---

### 2. 测试脚本中的 OSS 凭证

以下脚本需要配置 OSS AccessKey：

- `scripts/test_endpoint_format.py`
- `scripts/test_with_virtual_host.py`
- `scripts/diagnose_oss_permissions.py`
- `scripts/verify_fix.sh`

将以下占位符替换为实际值：

```python
ACCESS_KEY_ID = 'YOUR_ACCESS_KEY_ID'  # 替换为您的 AccessKey ID
SECRET_ACCESS_KEY = 'YOUR_SECRET_ACCESS_KEY'  # 替换为您的 Secret Key
```

**注意**：
- 这些脚本仅用于测试和诊断
- 生产环境中，建议使用环境变量而非硬编码
- 使用 RAM 子账号而非主账号

---

### 3. 文档中的示例配置

以下文档包含示例配置：

- `docs/快速参考.md`
- `docs/OSS集成完整指南.md`

这些文档中的占位符仅作为示例，实际配置时请在 Label Studio Web UI 中输入真实的凭证。

---

## 🔐 安全最佳实践

### 1. 密码管理

- ✅ 使用密码管理器生成和存储密码
- ✅ 定期更换密码
- ✅ 不要在代码仓库中提交明文密码
- ✅ 使用环境变量或密钥管理服务

### 2. AccessKey 管理

- ✅ 使用 RAM 子账号，授予最小必需权限
- ✅ 定期轮换 AccessKey
- ✅ 启用 MFA（多因素认证）
- ✅ 监控 AccessKey 使用情况

### 3. 网络安全

- ✅ 使用 HTTPS（配置 SSL 证书）
- ✅ 配置防火墙规则，限制访问来源
- ✅ 定期更新系统和软件包
- ✅ 启用日志记录和监控

---

## 🚀 快速配置步骤

### 步骤 1：配置 docker-compose.yml

```bash
# 编辑配置文件
vim docker-compose.yml

# 替换以下内容：
# 1. POSTGRES_PASSWORD: 设置数据库密码
# 2. POSTGRE_PASSWORD: 设置相同的数据库密码
# 3. LABEL_STUDIO_HOST: 设置服务器地址
```

### 步骤 2：启动服务

```bash
# 启动 Docker Compose
sudo docker-compose up -d

# 查看服务状态
sudo docker-compose ps

# 查看日志
sudo docker-compose logs -f
```

### 步骤 3：应用修补脚本

```bash
# 应用 OSS 集成修补
cd scripts
bash patch_label_studio.sh
bash fix_aliyuncs_domain.sh

# 重启服务
sudo docker restart label-studio-app

# 验证修补
bash verify_fix.sh
```

### 步骤 4：配置云存储

1. 访问 Label Studio Web UI：`http://your-server-ip`
2. 创建账号并登录
3. 进入 Settings → Cloud Storage
4. 添加 S3 存储，填入 OSS 配置：
   - Storage Type: Amazon S3
   - Bucket Name: 您的 OSS Bucket 名称
   - Region Name: us-east-1
   - S3 Endpoint: https://oss-cn-region.aliyuncs.com
   - Access Key ID: 您的 AccessKey ID
   - Secret Access Key: 您的 Secret Key
   - ☑️ Use pre-signed URLs
   - ☑️ Treat every bucket object as a source file

5. 点击 "Test Connection"
6. 如果成功，点击 "Add Storage"
7. 点击 "Sync Storage" 同步文件

---

## 📚 相关文档

- [快速开始](./QUICKSTART.md) - 快速部署指南
- [OSS 集成完整指南](./docs/OSS集成完整指南.md) - 详细的集成步骤
- [故障排查](./docs/TROUBLESHOOTING_JPG_IMPORT.md) - 常见问题解决

---

## 💡 提示

### 使用环境变量（推荐）

您可以创建 `.env` 文件来管理敏感信息：

```bash
# 创建 .env 文件
cat > .env << 'EOF'
POSTGRES_PASSWORD=your_secure_password
LABEL_STUDIO_HOST=http://your-server-ip
OSS_ACCESS_KEY_ID=your_access_key_id
OSS_SECRET_ACCESS_KEY=your_secret_access_key
EOF

# 设置权限
chmod 600 .env
```

然后在 `docker-compose.yml` 中引用：

```yaml
environment:
  - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
  - LABEL_STUDIO_HOST=${LABEL_STUDIO_HOST}
```

**注意**：`.env` 文件已在 `.gitignore` 中排除，不会被提交到代码仓库。

---

## 🆘 获取帮助

如果遇到问题，请：

1. 查看 [故障排查文档](./docs/TROUBLESHOOTING_JPG_IMPORT.md)
2. 查看 Docker 日志：`sudo docker logs label-studio-app --tail 100`
3. 运行诊断脚本：`cd scripts && bash verify_fix.sh`
4. 查看 [OSS 集成完整指南](./docs/OSS集成完整指南.md)

---

**维护**: DevOps Team  
**更新**: 2025-11-08  
**版本**: 1.0

