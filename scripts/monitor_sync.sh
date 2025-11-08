#!/bin/bash
echo "开始监控同步日志..."
echo "按 Ctrl+C 停止监控"
echo ""
sudo docker logs -f label-studio-app 2>&1 | grep --line-buffered -i "sync\|import\|scan\|create\|task\|error\|exception"
