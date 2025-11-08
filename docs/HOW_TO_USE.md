# 如何继续测试和实际应用

## 🎯 现在你可以开始了！

所有代码已经修改完成并经过优化，下面是具体的测试和应用步骤。

---

## 第一步：测试单个文件（5 分钟）

### 1.1 运行测试

```bash
cd /home/ecs-user/tranfer-PQT2JPG
python extract_images.py
```

### 1.2 观察输出

你应该看到类似这样的输出：

```
================================================================================
开始处理文件: huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005.parquet
================================================================================
文件大小检查通过 (441.96 MB)
开始下载...
下载完成
开始分析parquet文件...
检测到 Image 类型
文件包含 557 条记录，将分批处理
处理批次 [1-20/557]
[1/557] 处理图片: image_000000.png (578556 bytes)
上传成功: huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005/image_000000.png
...
```

### 1.3 验证结果

**方法 1：使用 OSS 控制台**
1. 登录阿里云 OSS 控制台
2. 进入 bucket: `gen-benchmark`
3. 导航到: `huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005/`
4. 检查是否有图片文件

**方法 2：使用 ossutil（如果已安装）**
```bash
ossutil ls oss://gen-benchmark/huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005/ | head -20
```

### 1.4 检查图片质量

随机下载 2-3 张图片，确认：
- ✅ 图片能正常打开
- ✅ 图片内容正确
- ✅ 图片格式合适（PNG/JPG）

---

## 第二步：配置目标目录

### 2.1 编辑配置文件

```bash
cd /home/ecs-user/tranfer-PQT2JPG
vim config.py  # 或使用 nano
```

### 2.2 添加你的目录

找到 `TARGET_DIRECTORIES` 部分，添加需要处理的目录：

```python
TARGET_DIRECTORIES = [
    'huggingface/PrismaX_MSEarth_MCQ/data/',
    'huggingface/另一个数据集/data/',      # 添加更多目录
    'huggingface/第三个数据集/data/',
]
```

### 2.3 调整参数（可选）

如果服务器内存较小，可以降低批处理大小：

```python
# 默认值
BATCH_SIZE = 20

# 如果内存不足，改为：
BATCH_SIZE = 10  # 或 5
```

---

## 第三步：批量处理

### 3.1 启动批量处理（后台运行）

```bash
cd /home/ecs-user/tranfer-PQT2JPG
nohup python process_all_files.py > process_all.log 2>&1 &
```

### 3.2 记录进程 ID（可选）

```bash
echo $! > process.pid
echo "进程 ID: $(cat process.pid)"
```

### 3.3 查看实时日志

```bash
tail -f process_all.log
```

按 `Ctrl+C` 退出日志查看（不会停止处理）

---

## 第四步：监控进度

### 4.1 使用快速检查脚本

```bash
cd /home/ecs-user/tranfer-PQT2JPG
./check_status.sh
```

输出示例：
```
==================================
  Parquet 图片处理 - 状态检查
==================================

📊 进程状态:
  ✅ 处理进程正在运行
     PID: 12345, CPU: 25.3%, MEM: 2.1%

📈 处理统计:
  已上传图片: 1234 张
  已处理文件: 2 个
  ✅ 错误数量: 0

📝 最新日志 (最近 15 行):
  ...
```

### 4.2 手动检查命令

```bash
# 查看进程
ps aux | grep "python process_all" | grep -v grep

# 查看统计
echo "已处理图片: $(grep -c '上传成功' process_all.log)"
echo "已处理文件: $(grep -c '处理完成' process_all.log)"
echo "错误数量: $(grep -c 'ERROR' process_all.log)"

# 查看最新日志
tail -50 process_all.log

# 查看错误（如果有）
grep ERROR process_all.log
```

---

## 第五步：处理完成后

### 5.1 验证结果

1. **检查日志**
   ```bash
   grep "处理完成" process_all.log
   ```

2. **检查 OSS**
   - 登录 OSS 控制台
   - 检查各个输出目录
   - 随机抽查几张图片

3. **统计信息**
   ```bash
   echo "总共处理图片: $(grep -c '上传成功' process_all.log)"
   echo "总共处理文件: $(grep -c '处理完成' process_all.log)"
   ```

### 5.2 清理（可选）

如果一切正常，可以清理日志文件：

```bash
# 备份日志
cp process_all.log process_all.log.backup

# 清理
rm process_all.log
```

---

## 常见操作

### 停止处理

```bash
# 方法 1：使用进程 ID
kill $(cat process.pid)

# 方法 2：查找并停止
pkill -f "python process_all_files.py"

# 确认已停止
ps aux | grep "python process_all" | grep -v grep
```

### 继续处理（中断后）

直接重新运行即可，会自动跳过已处理的文件：

```bash
nohup python process_all_files.py > process_all.log 2>&1 &
```

### 重新处理某个文件

如果需要重新处理某个文件，删除 OSS 上对应的输出目录：

```bash
# 使用 ossutil（如果已安装）
ossutil rm -r oss://gen-benchmark/huggingface/dataset/data/train-00000/

# 然后重新运行处理脚本
```

### 并行处理多个目录

如果有多个独立的数据集，可以同时运行多个进程：

```bash
# 终端 1：处理数据集 1
cd /home/ecs-user/tranfer-PQT2JPG
# 修改 config.py 只包含数据集 1
python process_all_files.py > process_dir1.log 2>&1 &

# 终端 2：处理数据集 2
cd /home/ecs-user/tranfer-PQT2JPG
# 修改 config.py 只包含数据集 2
python process_all_files.py > process_dir2.log 2>&1 &
```

---

## 故障排除

### 问题 1：内存不足 (Out of Memory)

**症状**：进程突然终止，日志显示 "Killed" 或 "OOM"

**解决方案**：
```python
# 编辑 config.py
BATCH_SIZE = 5  # 降低批处理大小
```

然后重新运行。

### 问题 2：网络超时

**症状**：日志显示连接超时或下载失败

**解决方案**：
1. 检查网络连接
2. 检查 OSS 配置是否正确
3. 重新运行（会自动跳过已处理的）

### 问题 3：磁盘空间不足

**症状**：日志显示 "No space left on device"

**解决方案**：
```bash
# 检查磁盘空间
df -h /tmp

# 清理临时文件
rm -rf /tmp/parquet_processing/*

# 或更改临时目录到更大的磁盘
# 编辑 config.py
TEMP_DIR = '/path/to/larger/disk/temp'
```

### 问题 4：图片格式错误

**症状**：上传的图片无法打开或格式不对

**解决方案**：
1. 查看日志中的图片类型信息
   ```bash
   grep "检测到.*类型" process_all.log
   ```
2. 检查原始 parquet 文件的数据格式
3. 如需帮助，保留日志文件以便调试

---

## 性能优化

### 根据服务器配置调整参数

| 服务器内存 | 推荐 BATCH_SIZE | 预期速度 |
|-----------|----------------|---------|
| 512MB | 2-5 | 较慢 |
| 1GB | 5-10 | 中等 |
| 2GB | 10-20 | 较快 |
| 4GB+ | 20-50 | 快 |

### 提高处理速度

1. **增加批处理大小**（如果内存允许）
   ```python
   BATCH_SIZE = 30  # 或更大
   ```

2. **确保服务器与 OSS 在同一区域**
   - 减少网络延迟
   - 提高上传下载速度

3. **并行处理多个目录**
   - 利用多核 CPU
   - 同时处理多个数据集

---

## 最佳实践

### ✅ 推荐做法

1. **先测试后批量**
   - 新数据集先用 `extract_images.py` 测试
   - 确认无误后再批量处理

2. **定期检查进度**
   - 使用 `./check_status.sh` 或 `tail -f process_all.log`
   - 关注错误日志

3. **保留日志文件**
   - 便于追踪问题
   - 便于统计处理结果

4. **备份重要数据**
   - 虽然工具只在成功后删除原文件
   - 但建议提前备份

### ❌ 避免做法

1. 不要在没有测试的情况下直接批量处理
2. 不要在内存不足时使用过大的 BATCH_SIZE
3. 不要在磁盘空间不足时运行
4. 不要忽略错误日志

---

## 快速命令参考

```bash
# 测试单个文件
python extract_images.py

# 批量处理（后台）
nohup python process_all_files.py > process_all.log 2>&1 &

# 查看状态
./check_status.sh

# 查看实时日志
tail -f process_all.log

# 查看统计
grep -c "上传成功" process_all.log

# 查看错误
grep ERROR process_all.log

# 停止处理
pkill -f "python process_all"

# 检查进程
ps aux | grep "python process_all" | grep -v grep
```

---

## 获取帮助

### 文档索引

| 文档 | 内容 |
|------|------|
| `QUICK_START.md` | 5 分钟快速上手 |
| `HOW_TO_USE.md` | 详细使用指南（本文件） |
| `TESTING_GUIDE.md` | 测试流程和监控 |
| `README.md` | 完整功能说明 |
| `PROJECT_SUMMARY.md` | 项目概述和技术细节 |

### 调试信息

如果遇到问题，请提供以下信息：

1. 错误日志
   ```bash
   grep -A 10 ERROR process_all.log
   ```

2. 系统信息
   ```bash
   free -h  # 内存使用
   df -h    # 磁盘空间
   ```

3. 配置信息
   ```bash
   grep "BATCH_SIZE\|MAX_FILE_SIZE" config.py
   ```

---

## 🎉 开始使用

现在一切准备就绪！按照上面的步骤开始测试和使用吧：

```bash
cd /home/ecs-user/tranfer-PQT2JPG

# 第一步：测试
python extract_images.py

# 第二步：检查结果
# （在 OSS 控制台查看）

# 第三步：批量处理
nohup python process_all_files.py > process_all.log 2>&1 &

# 第四步：监控进度
tail -f process_all.log
```

**祝你使用顺利！** 🚀

