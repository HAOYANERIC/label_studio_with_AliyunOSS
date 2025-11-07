# Label Studio 快速开始

## 🎉 部署成功！

Label Studio 已经成功部署并运行。

## 📍 访问地址

**Web 界面**: http://YOUR_SERVER_IP

## 🔑 首次登录

1. 在浏览器中打开：http://YOUR_SERVER_IP
2. 第一次访问时，系统会要求创建管理员账户
3. 填写以下信息：
   - 邮箱地址
   - 密码（至少 8 位）
   - 用户名

## ✅ 当前服务状态

所有服务正常运行：

```
✓ Label Studio 应用    - 运行中
✓ PostgreSQL 数据库   - 运行中  
✓ Nginx 反向代理      - 运行中
```

## 🚀 常用操作

### 查看服务状态
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose ps
```

### 查看日志
```bash
cd /home/ecs-user/label-studio-deploy
sudo docker logs label-studio-app -f
```

### 重启服务
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose restart
```

### 停止服务
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose stop
```

### 启动服务
```bash
cd /home/ecs-user/label-studio-deploy
sudo /usr/local/bin/docker-compose up -d
```

## 📁 数据目录

- **应用数据**: `/home/ecs-user/label-studio-deploy/label-studio-data/`
- **数据库数据**: `/home/ecs-user/label-studio-deploy/postgres-data/`

请定期备份这两个目录！

## 📚 更多文档

查看完整的部署文档：`README.md`

## 🔧 技术支持

如有问题，请检查：
1. 服务状态：`sudo /usr/local/bin/docker-compose ps`
2. 应用日志：`sudo docker logs label-studio-app`
3. Nginx 日志：`sudo docker logs label-studio-nginx`

---

**部署时间**: 2025-11-06  
**服务器IP**: YOUR_SERVER_IP

