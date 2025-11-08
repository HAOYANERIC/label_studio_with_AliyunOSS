# 测试指南

## 快速测试流程

### 步骤 1：测试单个文件（5-10分钟）

```bash
cd /home/ecs-user/tranfer-PQT2JPG

# 运行测试脚本
python extract_images.py
```

**观察输出**：
- ✅ 是否成功找到 parquet 文件
- ✅ 是否成功下载文件
- ✅ 是否正确识别图片列
- ✅ 是否成功提取和上传图片
- ✅ 图片数量是否正确

**检查 OSS**：
```bash
# 使用阿里云 OSS 控制台或 ossutil 检查
# 应该能看到类似这样的目录结构：
# huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005/
#   ├── image_000000.png
#   ├── image_000001.png
#   └── ...
```

### 步骤 2：验证图片质量

随机下载几张图片，检查：
- ✅ 图片能否正常打开
- ✅ 图片内容是否正确
- ✅ 图片格式是否合适（PNG/JPG）
- ✅ 图片大小是否合理

### 步骤 3：小规模批量测试（可选）

如果想测试批量处理但不想处理所有文件：

```bash
# 修改 config.py，只保留一个目录
TARGET_DIRECTORIES = [
    'huggingface/PrismaX_MSEarth_MCQ/data/',
]

# 运行批量处理（前台，方便观察）
python process_all_files.py
```

按 `Ctrl+C` 可以随时中断，已处理的文件不会重复处理。

### 步骤 4：正式批量处理

确认测试无误后：

```bash
# 后台运行
nohup python process_all_files.py > process_all.log 2>&1 &

# 记录进程 ID
echo $! > process.pid

# 查看实时日志
tail -f process_all.log
```

## 监控命令

### 查看进程状态

```bash
# 检查进程是否在运行
ps aux | grep "python process_all" | grep -v grep

# 或使用保存的 PID
ps -p $(cat process.pid)
```

### 查看处理进度

```bash
# 实时日志（最新 50 行）
tail -50 process_all.log

# 实时滚动
tail -f process_all.log

# 查看统计信息
echo "已处理图片数: $(grep -c '上传成功' process_all.log)"
echo "已处理文件数: $(grep -c '处理完成' process_all.log)"
echo "错误数: $(grep -c 'ERROR' process_all.log)"
```

### 查看错误

```bash
# 查看所有错误
grep ERROR process_all.log

# 查看最近的错误
grep ERROR process_all.log | tail -10

# 查看详细错误堆栈
grep -A 10 ERROR process_all.log
```

## 停止处理

```bash
# 优雅停止（使用保存的 PID）
kill $(cat process.pid)

# 或强制停止
pkill -f "python process_all_files.py"

# 确认已停止
ps aux | grep "python process_all" | grep -v grep
```

## 恢复处理

如果处理中断，直接重新运行即可（会自动跳过已处理的文件）：

```bash
nohup python process_all_files.py > process_all.log 2>&1 &
```

## 测试检查清单

### 功能测试
- [ ] 能否正确扫描 parquet 文件
- [ ] 能否正确下载文件到本地
- [ ] 能否正确识别图片列
- [ ] 能否正确提取图片数据
- [ ] 能否正确上传到 OSS
- [ ] 能否正确清理临时文件

### 质量测试
- [ ] 图片格式是否正确（PNG/JPG）
- [ ] 图片内容是否完整
- [ ] 图片数量是否匹配
- [ ] 文件命名是否规范

### 性能测试
- [ ] 内存使用是否正常（不超过服务器限制）
- [ ] 处理速度是否合理
- [ ] 网络传输是否稳定

### 错误处理测试
- [ ] 单个图片失败不影响其他图片
- [ ] 中断后能否继续处理
- [ ] 错误日志是否清晰

## 预期性能

基于当前配置（BATCH_SIZE=20）：

- **单个图片处理时间**：0.05-0.2 秒（取决于图片大小）
- **单批次处理时间**：1-4 秒（20 张图片）
- **单个文件处理时间**：
  - 500 张图片：约 2-5 分钟
  - 1000 张图片：约 5-10 分钟
  - 5000 张图片：约 25-50 分钟

## 常见测试问题

### 问题 1：测试时内存不足

**解决方案**：
```python
# 在 config.py 中降低批处理大小
BATCH_SIZE = 5  # 从 20 降到 5
```

### 问题 2：测试时网络超时

**解决方案**：
- 检查网络连接
- 检查 OSS 配置是否正确
- 尝试重新运行（会自动跳过已处理的）

### 问题 3：图片格式不正确

**检查**：
```bash
# 查看日志中的图片类型信息
grep "检测到.*类型" process_all.log
```

### 问题 4：处理速度太慢

**优化方案**：
1. 检查网络带宽
2. 检查服务器与 OSS 是否在同一区域
3. 考虑增加 `BATCH_SIZE`（如果内存允许）

## 下一步

测试通过后，你可以：

1. **添加更多目录**：在 `config.py` 中添加其他需要处理的目录
2. **批量处理**：运行 `process_all_files.py` 处理所有文件
3. **定期检查**：使用监控命令查看处理进度
4. **验证结果**：处理完成后在 OSS 上验证输出

## 技巧

### 并行处理多个目录

如果有多个独立的目录，可以同时运行多个进程：

```bash
# 终端 1：处理目录 1
cd /home/ecs-user/tranfer-PQT2JPG
# 临时修改配置只处理第一个目录
python -c "
from config import *
TARGET_DIRECTORIES = ['huggingface/dataset1/data/']
exec(open('process_all_files.py').read())
" > process_dir1.log 2>&1 &

# 终端 2：处理目录 2
python -c "
from config import *
TARGET_DIRECTORIES = ['huggingface/dataset2/data/']
exec(open('process_all_files.py').read())
" > process_dir2.log 2>&1 &
```

### 定时检查进度

```bash
# 创建一个监控脚本
cat > check_progress.sh << 'EOF'
#!/bin/bash
echo "=== 处理进度 ==="
echo "已处理图片: $(grep -c '上传成功' process_all.log)"
echo "已处理文件: $(grep -c '处理完成' process_all.log)"
echo "错误数量: $(grep -c 'ERROR' process_all.log)"
echo ""
echo "=== 最新日志 ==="
tail -20 process_all.log
EOF

chmod +x check_progress.sh

# 每隔 5 分钟检查一次
watch -n 300 ./check_progress.sh
```

