#!/bin/bash

# Label Studio 管理脚本

cd /home/ecs-user/label-studio-deploy

case "$1" in
  start)
    echo "🚀 启动 Label Studio 服务..."
    sudo /usr/local/bin/docker-compose up -d
    echo "✅ 服务已启动！访问地址: http://YOUR_SERVER_IP"
    ;;
  stop)
    echo "🛑 停止 Label Studio 服务..."
    sudo /usr/local/bin/docker-compose stop
    echo "✅ 服务已停止！"
    ;;
  restart)
    echo "🔄 重启 Label Studio 服务..."
    sudo /usr/local/bin/docker-compose restart
    echo "✅ 服务已重启！"
    ;;
  status)
    echo "📊 Label Studio 服务状态："
    sudo /usr/local/bin/docker-compose ps
    ;;
  logs)
    if [ -n "$2" ]; then
      echo "📜 查看 $2 服务日志..."
      sudo docker logs label-studio-$2 -f
    else
      echo "📜 查看所有服务日志..."
      sudo /usr/local/bin/docker-compose logs -f
    fi
    ;;
  update)
    echo "⬆️  更新 Label Studio..."
    sudo /usr/local/bin/docker-compose pull
    sudo /usr/local/bin/docker-compose up -d
    echo "✅ 更新完成！"
    ;;
  backup)
    BACKUP_DIR="/home/ecs-user/backups/label-studio-$(date +%Y%m%d-%H%M%S)"
    echo "💾 创建备份到: $BACKUP_DIR"
    mkdir -p "$BACKUP_DIR"
    sudo cp -r label-studio-data "$BACKUP_DIR/"
    sudo cp -r postgres-data "$BACKUP_DIR/"
    sudo cp docker-compose.yml "$BACKUP_DIR/"
    sudo cp nginx/nginx.conf "$BACKUP_DIR/"
    echo "✅ 备份完成！"
    ;;
  *)
    echo "Label Studio 管理脚本"
    echo ""
    echo "用法: $0 {start|stop|restart|status|logs|update|backup}"
    echo ""
    echo "命令说明："
    echo "  start    - 启动所有服务"
    echo "  stop     - 停止所有服务"
    echo "  restart  - 重启所有服务"
    echo "  status   - 查看服务状态"
    echo "  logs     - 查看日志（可选：logs app|postgres|nginx）"
    echo "  update   - 更新 Label Studio 到最新版本"
    echo "  backup   - 备份数据"
    echo ""
    echo "示例："
    echo "  $0 start          # 启动服务"
    echo "  $0 logs app       # 查看应用日志"
    echo "  $0 backup         # 创建备份"
    exit 1
    ;;
esac

exit 0

