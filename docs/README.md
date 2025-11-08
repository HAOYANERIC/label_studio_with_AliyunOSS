# Parquet 图片解包工具

## 功能说明

这个工具用于处理阿里云 OSS 上的 parquet 文件，将其中的图片数据提取并上传回 OSS。

### 主要功能

1. **自动扫描目录**：扫描指定目录下的所有 `.parquet` 文件
2. **安全检查**：确保文件大小不超过 4GB（可配置）
3. **智能图片提取**：
   - 支持 PIL Image 对象（直接保存）
   - 支持 bytes 数据（自动识别格式）
   - 支持 base64 编码（自动解码）
   - 支持 URL 链接（自动下载）
4. **内存优化**：
   - 分批流式处理，适合低内存服务器
   - 每张图片处理后立即上传并清理
   - 临时文件自动清理
5. **批量处理**：可同时处理多个目录

### 输出结构

对于每个 parquet 文件，在其所在目录创建同名文件夹存放解包的图片：

```
原始文件：huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005.parquet
输出目录：huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005/
  ├── image_000000.png
  ├── image_000001.png
  └── ...
```

## 快速开始

### 1. 安装依赖

```bash
cd /home/ecs-user/tranfer-PQT2JPG
pip install -r requirements.txt
```

### 2. 配置目标目录

编辑 `config.py` 文件，在 `TARGET_DIRECTORIES` 列表中添加要处理的目录：

```python
TARGET_DIRECTORIES = [
    'huggingface/PrismaX_MSEarth_MCQ/data/',
    # 添加更多目录...
]
```

### 3. 测试单个文件（推荐先测试）

使用 `extract_images.py` 测试单个文件：

```bash
python extract_images.py
```

这个脚本会：
- 处理配置中第一个目录的第一个 parquet 文件
- 提取并上传图片
- 显示详细的处理信息
- **不会删除原始 parquet 文件**（安全测试）

### 4. 批量处理所有文件

确认测试无误后，使用 `process_all_files.py` 处理所有文件：

```bash
# 前台运行（可以看到实时输出）
python process_all_files.py

# 或者后台运行（推荐用于大批量处理）
nohup python process_all_files.py > process_all.log 2>&1 &

# 查看后台运行日志
tail -f process_all.log
```

## 配置说明

编辑 `config.py` 文件进行配置：

### OSS 配置
已配置完成，无需修改。

### 处理配置

```python
# 文件大小限制（字节）
MAX_FILE_SIZE = 4 * 1024 * 1024 * 1024  # 4GB

# 临时目录
TEMP_DIR = '/tmp/parquet_processing'

# 图片质量（1-100，仅用于 JPG 格式）
IMAGE_QUALITY = 95

# 批处理大小（每批处理的记录数）
# 内存不足时可降低此值（如改为 10 或 5）
BATCH_SIZE = 20

# 目标目录列表
TARGET_DIRECTORIES = [
    'your/directory/path/',
]
```

## 使用场景

### 场景 1：测试新数据集

```bash
# 1. 在 config.py 中添加目录
TARGET_DIRECTORIES = ['huggingface/new_dataset/data/']

# 2. 先测试单个文件
python extract_images.py

# 3. 检查 OSS 上的输出是否正确
# 4. 确认无误后批量处理
python process_all_files.py
```

### 场景 2：处理多个数据集

```bash
# 在 config.py 中添加多个目录
TARGET_DIRECTORIES = [
    'huggingface/dataset1/data/',
    'huggingface/dataset2/data/',
    'huggingface/dataset3/data/',
]

# 运行批量处理
nohup python process_all_files.py > process_all.log 2>&1 &
```

### 场景 3：检查处理进度

```bash
# 查看实时日志
tail -f process_all.log

# 查看最近 100 行
tail -100 process_all.log

# 搜索错误信息
grep ERROR process_all.log

# 搜索成功处理的文件
grep "处理完成" process_all.log
```

### 场景 4：中断后继续处理

工具会自动跳过已处理的文件（检查输出目录是否存在），可以直接重新运行：

```bash
python process_all_files.py
```

## 工具文件说明

| 文件 | 用途 |
|------|------|
| `config.py` | 配置文件（OSS、处理参数、目标目录） |
| `parquet_processor.py` | 核心处理类（ParquetImageProcessor） |
| `extract_images.py` | **测试工具**：处理单个文件，不删除原文件 |
| `process_all_files.py` | **生产工具**：批量处理所有文件 |
| `requirements.txt` | Python 依赖包列表 |

## 处理流程

```
1. 扫描目录 → 发现所有 .parquet 文件
2. 对每个文件：
   ├─ 检查文件大小（跳过超大文件）
   ├─ 检查输出目录（跳过已处理文件）
   ├─ 下载到本地临时目录
   ├─ 分批读取 parquet 数据
   ├─ 对每条记录：
   │  ├─ 识别图片列
   │  ├─ 提取图片数据
   │  ├─ 转换为标准格式
   │  ├─ 上传到 OSS
   │  └─ 清理本地副本
   └─ 清理临时文件
```

## 监控和调试

### 查看处理统计

```bash
# 统计已处理的图片数量
grep "上传成功" process_all.log | wc -l

# 查看处理速度
grep "处理批次" process_all.log | tail -20

# 查看文件处理进度
grep "进度:" process_all.log | tail -10
```

### 常见问题

**Q: 内存不足 (OOM) 怎么办？**
```python
# 在 config.py 中降低批处理大小
BATCH_SIZE = 10  # 或更小的值如 5
```

**Q: 如何跳过某个文件？**
```bash
# 在 OSS 上创建对应的输出目录，工具会自动跳过
# 例如：创建 huggingface/dataset/data/train-00000-of-00005/ 目录
```

**Q: 如何重新处理某个文件？**
```bash
# 删除 OSS 上对应的输出目录，然后重新运行
```

**Q: 处理中断了怎么办？**
```bash
# 直接重新运行，工具会自动跳过已处理的文件
python process_all_files.py
```

## 日志说明

日志包含以下关键信息：

- `发现parquet文件`: 扫描到的文件及大小
- `开始处理文件`: 当前处理的文件
- `处理批次 [X-Y/Total]`: 批次进度
- `上传成功`: 成功上传的图片
- `处理完成`: 文件处理完成
- `ERROR`: 错误信息（需要关注）

## 性能优化建议

1. **批处理大小**：根据服务器内存调整 `BATCH_SIZE`
   - 2GB 内存：建议 10-20
   - 1GB 内存：建议 5-10
   - 512MB 内存：建议 2-5

2. **并发处理**：如果有多个目录，可以分别运行多个进程
   ```bash
   # 终端1
   TARGET_DIRECTORIES = ['dir1/'] python process_all_files.py
   
   # 终端2
   TARGET_DIRECTORIES = ['dir2/'] python process_all_files.py
   ```

3. **网络优化**：确保服务器与 OSS 在同一区域，减少传输时间

## 注意事项

1. ⚠️ **测试优先**：处理新数据集前，务必先用 `extract_images.py` 测试
2. ⚠️ **备份重要数据**：虽然工具只在成功处理后才删除原文件，但建议提前备份
3. ⚠️ **监控磁盘空间**：确保 `/tmp` 有足够空间（至少 5GB）
4. ⚠️ **检查输出**：处理完成后，检查 OSS 上的图片是否正确
5. ✅ **自动恢复**：工具支持断点续传，中断后可直接重新运行

## 技术细节

- **内存管理**：使用 PyArrow 的流式读取，避免一次性加载整个文件
- **图片格式**：自动识别并保持原始格式（PNG/JPG/JPEG）
- **错误处理**：单个图片失败不影响其他图片的处理
- **并发安全**：使用文件锁机制，支持多进程并发处理不同目录

## 更新日志

- **2025-11-08**: 
  - 优化内存使用，支持低内存服务器
  - 添加批处理功能
  - 改进图片格式识别
  - 添加测试工具 `extract_images.py`
  - 完善错误处理和日志输出
