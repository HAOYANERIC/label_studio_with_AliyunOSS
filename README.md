# Parquet 图片解包工具

这是一个用于从 Parquet 文件中提取图片并上传到阿里云 OSS 的工具。

## 📚 文档

所有详细文档都在 `docs/` 目录中：

- **[docs/INDEX.md](docs/INDEX.md)** - 📚 文档索引（从这里开始）
- **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** - 🚀 部署和恢复指南
- **[docs/QUICK_START.md](docs/QUICK_START.md)** - ⚡ 5分钟快速上手
- **[docs/HOW_TO_USE.md](docs/HOW_TO_USE.md)** - 📖 详细使用指南
- **[docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md)** - 🧪 测试指南
- **[docs/PROJECT_SUMMARY.md](docs/PROJECT_SUMMARY.md)** - 🔍 项目概述和技术细节

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.py`，设置：
- 阿里云 OSS 配置
- 目标目录列表
- 处理参数

### 3. 测试

```bash
# 测试单个文件（不会删除原文件）
python extract_images.py
```

### 4. 批量处理

```bash
# 后台运行
nohup python process_all_files.py > process_all.log 2>&1 &

# 查看状态
./check_status.sh
```

## 📁 项目结构

```
tranfer-PQT2JPG/
├── config.py                    # 配置文件
├── parquet_processor.py         # 核心处理类
├── extract_images.py            # 测试工具
├── process_all_files.py         # 批量处理工具
├── check_status.sh              # 状态检查脚本
├── requirements.txt             # Python 依赖
└── docs/                        # 文档目录
    ├── INDEX.md                 # 文档索引
    ├── QUICK_START.md          # 快速开始
    ├── HOW_TO_USE.md           # 详细使用指南
    └── ...                      # 其他文档
```

## ⚙️ 核心功能

- ✅ 自动识别 Parquet 文件中的图片列
- ✅ 支持多种图片格式（PIL Image、bytes、base64、URL）
- ✅ 流式处理，低内存占用
- ✅ 批量处理，支持断点续传
- ✅ 自动上传到阿里云 OSS
- ✅ 详细的日志和错误处理

## 💡 使用场景

- 从 HuggingFace 数据集中提取图片
- 批量处理大型 Parquet 文件
- 将图片数据迁移到 OSS

## 📖 更多信息

请查看 [docs/INDEX.md](docs/INDEX.md) 获取完整文档。

## 🔧 技术栈

- Python 3.x
- PyArrow (Parquet 处理)
- OSS2 (阿里云 OSS SDK)
- Pillow (图片处理)
- Requests (文件下载)

## 📝 许可

MIT License

