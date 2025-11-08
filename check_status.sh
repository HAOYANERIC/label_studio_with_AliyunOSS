#!/bin/bash
# 快速检查处理状态

echo "=================================="
echo "  Parquet 图片处理 - 状态检查"
echo "=================================="
echo ""

# 检查进程
echo "📊 进程状态:"
if ps aux | grep -q "[p]ython process_all_files.py"; then
    echo "  ✅ 处理进程正在运行"
    ps aux | grep "[p]ython process_all_files.py" | awk '{print "     PID: " $2 ", CPU: " $3 "%, MEM: " $4 "%"}'
else
    echo "  ⚠️  处理进程未运行"
fi
echo ""

# 检查日志文件
if [ -f "process_all.log" ]; then
    echo "📈 处理统计:"
    
    # 已处理图片数
    image_count=$(grep -c "上传成功" process_all.log 2>/dev/null || echo "0")
    echo "  已上传图片: $image_count 张"
    
    # 已处理文件数
    file_count=$(grep -c "处理完成" process_all.log 2>/dev/null || echo "0")
    echo "  已处理文件: $file_count 个"
    
    # 错误数
    error_count=$(grep -c "ERROR" process_all.log 2>/dev/null || echo "0")
    if [ "$error_count" -gt 0 ]; then
        echo "  ⚠️  错误数量: $error_count"
    else
        echo "  ✅ 错误数量: 0"
    fi
    
    echo ""
    echo "📝 最新日志 (最近 15 行):"
    echo "  --------------------------------"
    tail -15 process_all.log | sed 's/^/  /'
    echo "  --------------------------------"
else
    echo "⚠️  未找到日志文件 process_all.log"
fi

echo ""
echo "💡 提示:"
echo "  - 查看实时日志: tail -f process_all.log"
echo "  - 查看错误: grep ERROR process_all.log"
echo "  - 停止处理: pkill -f 'python process_all'"
echo ""

