# Label Studio with Aliyun OSS - 配置说明

## 快速部署

### 1. 修改 docker-compose.yml

编辑 `docker-compose.yml`，替换以下占位符：

```yaml
environment:
  POSTGRES_PASSWORD: YOUR_POSTGRES_PASSWORD  # 修改为安全的密码
  POSTGRE_PASSWORD: YOUR_POSTGRES_PASSWORD   # 修改为与上面相同的密码
  LABEL_STUDIO_HOST: http://YOUR_SERVER_IP   # 修改为你的服务器公网 IP
```

**示例**：
```yaml
environment:
  POSTGRES_PASSWORD: MySecurePass123!
  POSTGRE_PASSWORD: MySecurePass123!
  LABEL_STUDIO_HOST: http://1.2.3.4
```

### 2. 配置 OSS 相关信息

需要修改的文件：
- `scripts/setup_oss_cors.sh` - OSS CORS 配置脚本
- `scripts/test_endpoint_format.py` - OSS 测试脚本
- `scripts/test_with_virtual_host.py` - 虚拟托管测试脚本
- `scripts/diagnose_oss_permissions.py` - 权限诊断脚本

在这些文件中，将以下占位符替换为实际值：
- `YOUR_OSS_ACCESS_KEY_ID` → 你的阿里云 OSS AccessKey ID
- `YOUR_OSS_ACCESS_KEY_SECRET` → 你的阿里云 OSS AccessKey Secret
- `YOUR_BUCKET_NAME` → 你的 OSS Bucket 名称
- `YOUR_SERVER_IP` → 你的服务器公网 IP

### 3. 创建必要的目录

```bash
mkdir -p postgres-data label-studio-data
```

### 4. 启动服务

```bash
# 赋予管理脚本执行权限
chmod +x manage.sh

# 启动所有服务
./manage.sh start

# 查看状态
./manage.sh status

# 查看日志
./manage.sh logs
```

### 5. 访问 Label Studio

打开浏览器访问：`http://YOUR_SERVER_IP`

首次访问需要创建管理员账号。

## OSS 集成配置

### 在 Label Studio 中配置 OSS 存储

1. 登录 Label Studio
2. 进入项目设置 → Cloud Storage
3. 添加 S3 存储（兼容 OSS）
4. 填写配置：
   - **Bucket Name**: 你的 OSS Bucket 名称
   - **Bucket Prefix**: 数据路径前缀（如 `Computer/`）
   - **Region**: `cn-shanghai`（根据你的区域）
   - **S3 Endpoint**: `https://YOUR_BUCKET_NAME.oss-cn-shanghai.aliyuncs.com`
   - **Access Key ID**: 你的 OSS AccessKey ID
   - **Secret Access Key**: 你的 OSS AccessKey Secret
   - **S3 Addressing Style**: 选择 `Virtual-hosted style`

### 配置 OSS CORS

运行 CORS 配置脚本：

```bash
cd scripts
# 先编辑脚本中的 OSS 凭证
vim setup_oss_cors.sh

# 运行脚本
./setup_oss_cors.sh
```

CORS 规则会允许 Label Studio 访问 OSS 资源。

## 常用管理命令

```bash
# 启动服务
./manage.sh start

# 停止服务
./manage.sh stop

# 重启服务
./manage.sh restart

# 查看状态
./manage.sh status

# 查看日志
./manage.sh logs

# 清理所有数据（危险操作！）
./manage.sh clean
```

## 安全建议

### 1. 修改默认密码

不要使用示例中的密码，使用强密码：
- 至少 12 位
- 包含大小写字母、数字和特殊字符

### 2. 保护敏感文件

不要将包含真实凭证的文件提交到 Git：

```bash
# 将包含凭证的文件添加到 .gitignore
echo "docker-compose.yml" >> .gitignore
echo "scripts/*.py" >> .gitignore
```

### 3. 使用环境变量（推荐）

创建 `.env` 文件（不要提交到 Git）：

```bash
# .env
OSS_ACCESS_KEY_ID=your_key_id
OSS_ACCESS_KEY_SECRET=your_secret
OSS_BUCKET_NAME=your_bucket
SERVER_IP=your_server_ip
POSTGRES_PASSWORD=your_password
```

在 `docker-compose.yml` 中引用：

```yaml
environment:
  - POSTGRE_PASSWORD=${POSTGRES_PASSWORD}
  - LABEL_STUDIO_HOST=http://${SERVER_IP}
```

### 4. 配置防火墙

只开放必要的端口：
- 80 (HTTP)
- 443 (HTTPS，如果配置了 SSL)

```bash
# 示例（使用 ufw）
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## 故障排除

### 问题：无法连接到数据库

- 检查 `docker-compose.yml` 中的密码是否一致
- 查看容器日志：`docker logs label-studio-postgres`

### 问题：无法访问 OSS 资源

1. 检查 OSS 凭证是否正确
2. 检查 CORS 配置是否正确
3. 运行诊断脚本：
   ```bash
   cd scripts
   python3 diagnose_oss_permissions.py
   ```

### 问题：Label Studio 无法启动

- 检查端口是否被占用：`netstat -tlnp | grep 80`
- 查看容器日志：`docker logs label-studio-app`
- 确保所有目录权限正确

## 更多文档

- [快速开始](QUICKSTART.md)
- [部署总结](DEPLOYMENT_SUMMARY.md)
- [完整文档](README.md)
- [OSS 集成指南](docs/OSS集成完整指南.md)

## 备份与恢复

### 备份数据

```bash
# 备份 PostgreSQL
docker exec label-studio-postgres pg_dump -U labelstudio labelstudio > backup.sql

# 备份 Label Studio 数据
tar -czf label-studio-data-backup.tar.gz label-studio-data/
```

### 恢复数据

```bash
# 恢复 PostgreSQL
docker exec -i label-studio-postgres psql -U labelstudio labelstudio < backup.sql

# 恢复 Label Studio 数据
tar -xzf label-studio-data-backup.tar.gz
```

## 技术支持

遇到问题？查看：
1. Label Studio 官方文档：https://labelstud.io/guide/
2. 阿里云 OSS 文档：https://help.aliyun.com/product/31815.html
3. Docker 文档：https://docs.docker.com/

