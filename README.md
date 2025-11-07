# Label Studio 部署说明

## 部署架构

本部署使用 Docker Compose 部署 Label Studio，包含以下组件：

1. **Label Studio 应用** (label-studio-app)
   - 镜像：heartexlabs/label-studio:latest
   - 端口：8080（容器内）
   - 数据持久化：./label-studio-data

2. **PostgreSQL 数据库** (label-studio-postgres)
   - 镜像：postgres:14
   - 端口：5432（容器内）
   - 数据持久化：./postgres-data

3. **Nginx 反向代理** (label-studio-nginx)
   - 镜像：nginx:latest
   - 端口：80（对外）
   - 配置文件：./nginx/nginx.conf

## 访问地址

- **Web 界面**：http://YOUR_SERVER_IP (或 http://localhost)
- **默认登录**：首次访问时需要创建管理员账户

## 常用管理命令

### 启动服务
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose up -d
```

### 停止服务
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose stop
```

### 重启服务
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose restart
```

### 查看服务状态
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose ps
```

### 查看日志
```bash
# 查看所有服务日志
sudo /usr/local/bin/docker-compose logs -f

# 查看特定服务日志
sudo docker logs label-studio-app -f
sudo docker logs label-studio-postgres -f
sudo docker logs label-studio-nginx -f
```

### 停止并删除所有容器
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose down
```

### 完全清理（包括数据卷）
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose down -v
```

## 数据备份

重要数据存储在以下目录：

- **Label Studio 数据**：`./label-studio-data/`
  - 包含上传的文件、导出的数据等
  
- **数据库数据**：`./postgres-data/`
  - PostgreSQL 数据库文件

建议定期备份这两个目录。

## 配置修改

### 修改 Label Studio 配置

编辑 `docker-compose.yml` 中的环境变量：

```bash
cd /home/ecs-user/label-studio-deploy
nano docker-compose.yml
```

修改后重启服务：

```bash
sudo /usr/local/bin/docker-compose restart label-studio
```

### 修改 Nginx 配置

编辑 Nginx 配置文件：

```bash
cd /home/ecs-user/label-studio-deploy
nano nginx/nginx.conf
```

修改后重启 Nginx：

```bash
sudo /usr/local/bin/docker-compose restart nginx
```

## 故障排查

### 容器一直重启

检查日志找出原因：
```bash
sudo docker logs label-studio-app --tail 100
```

### 无法访问 Web 界面

1. 检查容器状态：
   ```bash
   sudo /usr/local/bin/docker-compose ps
   ```

2. 检查端口是否正常监听：
   ```bash
   sudo netstat -tlnp | grep :80
   ```

3. 检查 Nginx 日志：
   ```bash
   sudo docker logs label-studio-nginx
   ```

### 权限问题

如果遇到权限错误，修复数据目录权限：
```bash
cd /home/ecs-user/label-studio-deploy
sudo chmod -R 777 label-studio-data
sudo chmod -R 777 postgres-data
```

## 安全建议

1. **修改数据库密码**
   - 在 `docker-compose.yml` 中修改 `POSTGRES_PASSWORD`

2. **配置防火墙**
   - 仅开放必要的端口（80, 443）
   - 限制访问源 IP

3. **启用 HTTPS**
   - 配置 SSL 证书
   - 修改 Nginx 配置支持 HTTPS

4. **定期备份**
   - 设置自动备份脚本
   - 定期测试恢复流程

## 系统要求

- Docker：20.10+
- Docker Compose：1.29+
- 内存：至少 2GB
- 磁盘：建议 20GB+（取决于数据量）

## 📚 阿里云 OSS 集成文档

本项目已完成与阿里云 OSS 的集成配置。相关文档和脚本已整理到专门的目录中。

### 文档目录

- **[OSS集成完整指南](./docs/OSS集成完整指南.md)** - 完整的集成过程、问题解决方案和技术细节
- **[OSS_CORS配置指南](./docs/OSS_CORS配置指南.md)** - 详细的 CORS 跨域配置步骤
- **[快速参考](./docs/快速参考.md)** - 常用命令和配置参数速查表

### 脚本目录

- `scripts/patch_label_studio.sh` - 修补 Label Studio 支持阿里云 OSS
- `scripts/fix_aliyuncs_domain.sh` - 修复阿里云域名验证问题
- `scripts/setup_oss_cors.sh` - 自动配置 OSS CORS 规则
- `scripts/diagnose_oss_permissions.py` - 诊断 OSS 权限问题
- `scripts/test_with_virtual_host.py` - 测试 OSS 虚拟托管样式连接
- `scripts/monitor_sync.sh` - 监控云存储同步状态
- `scripts/verify_fix.sh` - 验证修补是否生效

### 快速开始

1. **配置云存储**
   ```bash
   # 访问 Label Studio Web 界面
   # 导航到：Settings → Cloud Storage → Add Source Storage
   # 参考：docs/OSS集成完整指南.md
   ```

2. **配置 OSS CORS**
   ```bash
   # 按照文档配置阿里云 OSS CORS 规则
   # 详见：docs/OSS_CORS配置指南.md
   ```

3. **验证配置**
   ```bash
   cd /home/ecs-user/label-studio-deploy/scripts
   python3 test_with_virtual_host.py
   ```

### 常见问题

| 问题 | 文档 |
|------|------|
| Test Connection 失败 (403) | [OSS集成完整指南](./docs/OSS集成完整指南.md#问题-1-secondleveldomainforbidden-403-错误) |
| 图片无法显示（CORS） | [OSS_CORS配置指南](./docs/OSS_CORS配置指南.md) |
| 文件格式不支持 | [OSS集成完整指南](./docs/OSS集成完整指南.md#问题-3-unsupportedfileformaterror) |
| 快速命令查询 | [快速参考](./docs/快速参考.md) |

---

## 技术支持

- Label Studio 官方文档：https://labelstud.io/guide/
- GitHub：https://github.com/HumanSignal/label-studio
- 社区论坛：https://github.com/HumanSignal/label-studio/discussions

## 版本信息

- Label Studio：latest
- PostgreSQL：14
- Nginx：latest
- 阿里云 OSS 集成：已配置并测试 ✅

最后更新：2025-11-06

