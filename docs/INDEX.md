# 📚 文档索引

欢迎使用 Parquet 图片解包工具！根据你的需求选择合适的文档：

---

## 🚀 我想快速开始

**→ 阅读：[QUICK_START.md](QUICK_START.md)**

5 分钟快速上手指南，包含最常用的命令和操作。

---

## 📖 我想了解详细使用方法

**→ 阅读：[HOW_TO_USE.md](HOW_TO_USE.md)**

完整的测试和应用指南，包括：
- 详细的测试步骤
- 配置说明
- 监控方法
- 故障排除
- 最佳实践

---

## 🧪 我想了解测试流程

**→ 阅读：[TESTING_GUIDE.md](TESTING_GUIDE.md)**

详细的测试指南，包括：
- 测试流程
- 监控命令
- 性能指标
- 调试技巧

---

## 📋 我想了解完整功能

**→ 阅读：[README.md](README.md)**

完整的功能说明文档，包括：
- 功能介绍
- 安装配置
- 使用场景
- 注意事项

---

## 🔍 我想了解技术细节

**→ 阅读：[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)**

项目概述和技术细节，包括：
- 核心功能
- 代码结构
- 处理流程
- 性能指标
- 技术亮点

---

## 📂 文件说明

### 核心文件

| 文件 | 说明 |
|------|------|
| `config.py` | 配置文件（OSS、目标目录、参数） |
| `parquet_processor.py` | 核心处理类 |
| `extract_images.py` | 测试工具（单文件，不删除原文件） |
| `process_all_files.py` | 生产工具（批量处理） |
| `requirements.txt` | Python 依赖 |

### 文档文件

| 文件 | 说明 |
|------|------|
| `INDEX.md` | 文档索引（本文件） |
| `QUICK_START.md` | 快速开始（5 分钟） |
| `HOW_TO_USE.md` | 详细使用指南 |
| `TESTING_GUIDE.md` | 测试指南 |
| `README.md` | 完整功能说明 |
| `PROJECT_SUMMARY.md` | 项目概述 |

### 工具文件

| 文件 | 说明 |
|------|------|
| `check_status.sh` | 快速检查处理状态 |

---

## 🎯 常见场景快速导航

### 场景 1：第一次使用

1. 阅读 [QUICK_START.md](QUICK_START.md)
2. 运行 `python extract_images.py` 测试
3. 阅读 [HOW_TO_USE.md](HOW_TO_USE.md) 了解详细用法

### 场景 2：遇到问题

1. 查看 [HOW_TO_USE.md](HOW_TO_USE.md) 的"故障排除"部分
2. 查看 [TESTING_GUIDE.md](TESTING_GUIDE.md) 的"常见测试问题"
3. 检查日志：`grep ERROR process_all.log`

### 场景 3：需要优化性能

1. 阅读 [HOW_TO_USE.md](HOW_TO_USE.md) 的"性能优化"部分
2. 阅读 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 的"性能指标"
3. 根据服务器配置调整 `BATCH_SIZE`

### 场景 4：了解技术实现

1. 阅读 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
2. 查看 `parquet_processor.py` 源码
3. 查看处理流程图

---

## 💡 快速命令参考

```bash
# 测试单个文件
python extract_images.py

# 批量处理（后台）
nohup python process_all_files.py > process_all.log 2>&1 &

# 查看状态
./check_status.sh

# 查看实时日志
tail -f process_all.log

# 停止处理
pkill -f "python process_all"
```

---

## 📞 需要帮助？

### 检查日志

```bash
# 查看错误
grep ERROR process_all.log

# 查看统计
grep -c "上传成功" process_all.log

# 查看最新日志
tail -50 process_all.log
```

### 系统信息

```bash
# 内存使用
free -h

# 磁盘空间
df -h

# 进程状态
ps aux | grep python
```

---

## 🎓 推荐阅读顺序

### 新手用户

1. [QUICK_START.md](QUICK_START.md) - 快速开始
2. [HOW_TO_USE.md](HOW_TO_USE.md) - 详细使用
3. [TESTING_GUIDE.md](TESTING_GUIDE.md) - 测试指南

### 高级用户

1. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - 技术细节
2. [README.md](README.md) - 完整功能
3. 源码：`parquet_processor.py`

---

## 📊 文档更新

**最后更新：2025-11-08**

- ✅ 完成所有核心功能
- ✅ 优化内存使用
- ✅ 完善文档体系
- ✅ 添加测试工具

---

**选择一个文档开始吧！** 🚀

推荐从 [QUICK_START.md](QUICK_START.md) 开始！

