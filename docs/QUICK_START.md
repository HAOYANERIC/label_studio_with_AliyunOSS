# 快速开始 - 5 分钟上手

## 1️⃣ 测试单个文件（推荐首次使用）

```bash
cd /home/ecs-user/tranfer-PQT2JPG
python extract_images.py
```

✅ 这会处理第一个 parquet 文件，但**不会删除原文件**，安全测试！

---

## 2️⃣ 批量处理所有文件

### 前台运行（可看到实时输出）
```bash
python process_all_files.py
```

### 后台运行（推荐）
```bash
nohup python process_all_files.py > process_all.log 2>&1 &
```

---

## 3️⃣ 查看进度

```bash
# 实时日志
tail -f process_all.log

# 统计信息
echo "已处理图片: $(grep -c '上传成功' process_all.log)"
echo "已处理文件: $(grep -c '处理完成' process_all.log)"
```

---

## 4️⃣ 配置目标目录

编辑 `config.py`：

```python
TARGET_DIRECTORIES = [
    'huggingface/your_dataset/data/',  # 添加你的目录
]
```

---

## 常用命令

| 操作 | 命令 |
|------|------|
| 测试单个文件 | `python extract_images.py` |
| 批量处理 | `python process_all_files.py` |
| 后台运行 | `nohup python process_all_files.py > process_all.log 2>&1 &` |
| 查看日志 | `tail -f process_all.log` |
| 查看进度 | `tail -50 process_all.log` |
| 查看错误 | `grep ERROR process_all.log` |
| 停止处理 | `pkill -f "python process_all"` |
| 检查进程 | `ps aux \| grep "python process_all" \| grep -v grep` |

---

## 文件说明

| 文件 | 用途 |
|------|------|
| `extract_images.py` | 🧪 **测试工具** - 处理单个文件，不删除原文件 |
| `process_all_files.py` | 🚀 **生产工具** - 批量处理所有文件 |
| `config.py` | ⚙️ **配置文件** - 设置目标目录和参数 |

---

## 处理流程

```
扫描目录 → 发现 parquet 文件 → 下载 → 提取图片 → 上传到 OSS → 清理
```

每个 parquet 文件会生成一个同名目录存放图片：

```
train-00000-of-00005.parquet  →  train-00000-of-00005/
                                   ├── image_000000.png
                                   ├── image_000001.png
                                   └── ...
```

---

## 故障排除

### 内存不足？
编辑 `config.py`，降低批处理大小：
```python
BATCH_SIZE = 10  # 默认 20，可改为 10 或 5
```

### 中断后继续？
直接重新运行，会自动跳过已处理的文件：
```bash
python process_all_files.py
```

### 查看详细文档？
- 📖 完整文档：`README.md`
- 🧪 测试指南：`TESTING_GUIDE.md`

---

## 下一步

1. ✅ 先用 `extract_images.py` 测试
2. ✅ 检查 OSS 上的输出是否正确
3. ✅ 确认无误后用 `process_all_files.py` 批量处理
4. ✅ 使用 `tail -f process_all.log` 监控进度

**就是这么简单！** 🎉

