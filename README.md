# Hugging Face → 阿里云 OSS 传输工具

## 功能特点

✅ **流式传输** - 不占用磁盘空间，直接从 HF 下载流传输到 OSS  
✅ **国内镜像加速** - 自动使用 hf-mirror.com 镜像站点  
✅ **两种模式** - 支持下载整个仓库或特定文件夹  
✅ **并发传输** - 多线程并发提升传输效率  
✅ **断点续传** - 自动跳过已存在的文件  
✅ **失败重试** - 自动处理临时网络错误  
✅ **详细日志** - 完整的传输日志记录  
✅ **易于扩展** - 模块化设计，方便添加新功能  

## 文件结构

```
fetch-huggingface/
├── config.py              # 配置文件（OSS凭证、数据集列表等）
├── utils.py               # 工具函数（日志、进度跟踪等）
├── hf_downloader.py       # Hugging Face 下载器
├── oss_uploader.py        # 阿里云 OSS 上传器
├── stream_transfer.py     # 流式传输核心模块
├── main.py                # 主程序入口
├── speed_test.py          # 速度测试脚本
├── transfer.log           # 传输日志
└── transfer_results.json  # 传输结果统计
```

## 快速开始

### 1. 测试连接和速度

```bash
# 测试 OSS 连接和 HF 镜像速度
python3 speed_test.py
```

### 2. 测试模式（只列出文件，不传输）

```bash
# 查看配置文件中数据集的文件列表
python3 main.py --test
```

### 3. 从配置文件传输

编辑 `config.py` 中的 `DATASETS` 列表，然后运行：

```bash
python3 main.py --config
```

### 4. 从 URL 传输单个数据集

```bash
# 下载整个仓库
python3 main.py --url "https://huggingface.co/datasets/AI4Math/MathVista"

# 下载特定文件夹
python3 main.py --url "https://huggingface.co/datasets/PrismaX/SFE/tree/main/images"

# 指定 OSS 存储路径
python3 main.py --url "https://huggingface.co/datasets/mnist" --oss-prefix "my_datasets/mnist"
```

### 5. 交互式模式

```bash
python3 main.py --interactive
```

## 配置说明

### OSS 配置（config.py）

```python
OSS_CONFIG = {
    'access_key_id': 'YOUR_ACCESS_KEY_ID',
    'access_key_secret': 'YOUR_ACCESS_KEY_SECRET',
    'bucket_name': 'YOUR_BUCKET_NAME',
    'endpoint': 'oss-cn-shanghai.aliyuncs.com',
}
```

### 数据集配置（config.py）

```python
DATASETS = [
    {
        'name': 'PrismaX/SFE',           # HF 仓库名称
        'type': 'folder',                 # 'folder' 或 'repo'
        'path': 'images',                 # 文件夹路径（repo 类型则为 None）
        'oss_prefix': 'huggingface/PrismaX_SFE_images',  # OSS 存储路径
    },
    {
        'name': 'AI4Math/MathVista',
        'type': 'repo',
        'path': None,
        'oss_prefix': 'huggingface/AI4Math_MathVista',
    },
]
```

### 性能配置（config.py）

```python
STREAM_CONFIG = {
    'chunk_size': 8192,              # 8KB 每次读取
    'buffer_size': 10 * 1024 * 1024, # 10MB 缓冲区
    'max_workers': 3,                # 并发上传数量
    'retry_times': 3,                # 失败重试次数
}
```

## 工作原理

```
┌─────────────────┐
│  Hugging Face   │
│   (hf-mirror)   │
└────────┬────────┘
         │ 下载流
         ▼
┌─────────────────┐
│   ECS 服务器    │ ← 不落盘，流式处理
│  (内存缓冲)     │
└────────┬────────┘
         │ 上传流
         ▼
┌─────────────────┐
│   阿里云 OSS    │
│  (gen-benchmark)│
└─────────────────┘
```

## 技术亮点

### 1. 流式传输避免磁盘占用

```python
# 下载流
data_stream = downloader.download_file_stream(repo, file_path)

# 直接上传到 OSS（不写入磁盘）
uploader.upload_stream(oss_path, data_stream, file_size)
```

### 2. 自动处理大文件分片上传

- 小文件（< 10MB）：简单上传
- 大文件（≥ 10MB）：自动分片上传（每片 10MB）

### 3. 国内镜像加速

自动使用 hf-mirror.com 替代官方站点，速度提升显著。

### 4. 并发控制

使用 `ThreadPoolExecutor` 实现并发传输，可配置并发数量。

### 5. 智能跳过已存在文件

检查 OSS 上的文件是否存在且大小一致，避免重复传输。

## 日志和监控

### 实时进度显示

```
进度: 45/100 文件 | 1.2GB/3.5GB | 2.3 MB/s | 耗时: 8.5分钟 | 失败: 0
```

### 详细日志文件

所有操作记录在 `transfer.log` 中：

```
2025-11-07 10:30:15 - HF2OSS - INFO - 初始化流式传输管理器 (并发数: 3)
2025-11-07 10:30:16 - HF2OSS - INFO - 开始传输: AI4Math/MathVista
2025-11-07 10:30:20 - HF2OSS - INFO - 共发现 156 个文件，总大小: 886.23 MB
2025-11-07 10:30:25 - HF2OSS - INFO - 传输成功: train.parquet (123.45 MB, 2.3 MB/s)
...
```

### 传输结果统计

结果保存在 `transfer_results.json`：

```json
{
  "success": true,
  "repo_name": "AI4Math/MathVista",
  "total_files": 156,
  "success_files": 155,
  "failed_files": 1,
  "total_size": 928874496,
  "transferred_size": 922318848,
  "avg_speed": "2.3 MB/s",
  "failed_list": ["data/corrupted.parquet"]
}
```

## 常见问题

### 1. 磁盘空间不足

✅ 本工具使用流式传输，不需要落盘，理论上可以传输任意大小的数据集。

### 2. 网络不稳定导致失败

✅ 工具会自动跳过已传输的文件，重新运行即可继续。

### 3. HF 官方站点无法访问

✅ 工具默认使用 hf-mirror.com 国内镜像站点。

### 4. 如何查看失败的文件

查看 `transfer_results.json` 中的 `failed_list` 字段。

### 5. 如何重新传输失败的文件

只需重新运行相同的命令，工具会自动跳过已成功的文件，只传输失败的。

## 性能优化建议

1. **调整并发数**：根据 ECS 带宽和 OSS 限制调整 `max_workers`
2. **网络优化**：确保 ECS 和 OSS 在同一区域（如都在上海）
3. **分批传输**：对于超大数据集，可以分多次传输不同的文件夹

## 安全说明

- ⚠️ 不要将 `config.py` 提交到公开仓库（包含 OSS 密钥）
- ⚠️ 定期轮换 AccessKey
- ⚠️ 使用 RAM 用户而非主账号 AccessKey
- ✅ 当前配置的用户已具有 `AliyunOSSFullAccess` 权限

## 扩展示例

### 添加新的数据集

在 `config.py` 的 `DATASETS` 列表中添加：

```python
{
    'name': 'YOUR_ORG/YOUR_DATASET',
    'type': 'repo',  # 或 'folder'
    'path': None,    # 或 'specific/folder'
    'oss_prefix': 'huggingface/YOUR_DATASET',
}
```

### 自定义镜像站点

在 `config.py` 中修改：

```python
HF_MIRRORS = {
    'custom': 'https://your-custom-mirror.com',
    ...
}

DEFAULT_MIRROR = 'custom'
```

## 支持的数据集类型

- ✅ 文本数据集（CSV, JSON, Parquet 等）
- ✅ 图像数据集（PNG, JPG, WebP 等）
- ✅ 音频数据集（MP3, WAV, FLAC 等）
- ✅ 视频数据集（MP4, AVI 等）
- ✅ 混合类型数据集

## 版本历史

- **v1.0** (2025-11-07)
  - 初始版本
  - 支持整个仓库和特定文件夹传输
  - 流式传输，不占用磁盘
  - 国内镜像加速
  - 并发传输和断点续传

## 作者

Created for ECS-based Hugging Face to OSS transfer use case.

