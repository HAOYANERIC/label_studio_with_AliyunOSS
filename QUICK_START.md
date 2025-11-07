# ⚡ 快速开始指南

## 📋 当前状态

```
工作目录: /home/ecs-user/fetch-huggingface
Python 版本: 3.6.8
依赖包: ✅ 已安装 (huggingface-hub, oss2, requests)

连接状态:
  ✅ OSS 连接正常 (上传速度: 2.83 MB/s)
  ✅ HF 镜像正常 (hf-mirror.com)
  ❌ HF 官方站点无法访问（国内网络限制，使用镜像）

配置的数据集:
  1. PrismaX/SFE/images → 1,000 文件, 49.49 MB
  2. AI4Math/MathVista → 8 文件, 1.63 GB
  
总计: 1,008 文件, 约 1.68 GB
预计耗时: 约 26 分钟（按 3 MB/s 平均速度）
```

---

## 🚀 三步开始传输

### 第一步: 进入工作目录

```bash
cd /home/ecs-user/fetch-huggingface
```

### 第二步: 测试模式（可选但推荐）

```bash
python3 main.py --test
```

这会列出所有将要传输的文件，但不会实际下载。

### 第三步: 开始传输

```bash
python3 main.py --config
```

输入 `yes` 确认后开始传输。

---

## 📊 监控传输

### 实时进度

传输过程中会显示：
```
进度: 45/100 文件 | 1.2GB/3.5GB | 2.3 MB/s | 耗时: 8.5分钟 | 失败: 0
```

### 查看日志（新开一个终端）

```bash
# 实时监控日志
tail -f /home/ecs-user/fetch-huggingface/transfer.log

# 只看错误
tail -f /home/ecs-user/fetch-huggingface/transfer.log | grep ERROR
```

---

## 🎯 常用命令速查

```bash
# 进入工作目录
cd /home/ecs-user/fetch-huggingface

# 测试连接和速度
python3 speed_test.py

# 测试模式（列出文件）
python3 main.py --test

# 从配置文件传输
python3 main.py --config

# 从 URL 传输
python3 main.py --url "https://huggingface.co/datasets/username/dataset"

# 交互式模式
python3 main.py --interactive

# 查看帮助
python3 main.py --help

# 查看日志
cat transfer.log
tail -50 transfer.log

# 查看传输结果
cat transfer_results.json | python3 -m json.tool

# 清空日志（如果太大）
> transfer.log
```

---

## ⚙️ 快速配置调整

### 修改并发数

编辑 `config.py` 第 32 行：

```python
'max_workers': 3,  # 改成 5 或 10
```

### 添加新数据集

编辑 `config.py` 第 23-33 行的 `DATASETS` 列表：

```python
DATASETS = [
    # ... 现有数据集 ...
    
    # 添加新的
    {
        'name': 'username/dataset',
        'type': 'repo',  # 或 'folder'
        'path': None,    # 或 'subfolder/path'
        'oss_prefix': 'huggingface/dataset_name',
    },
]
```

### 修改 OSS 配置

编辑 `config.py` 第 6-11 行：

```python
OSS_CONFIG = {
    'access_key_id': 'YOUR_KEY',
    'access_key_secret': 'YOUR_SECRET',
    'bucket_name': 'YOUR_BUCKET',
    'endpoint': 'oss-cn-shanghai.aliyuncs.com',
}
```

---

## 🔥 实战示例

### 示例 1: 传输当前配置的数据集

```bash
cd /home/ecs-user/fetch-huggingface
python3 main.py --config
# 输入 yes 确认
```

### 示例 2: 传输新的数据集

```bash
cd /home/ecs-user/fetch-huggingface
python3 main.py --url "https://huggingface.co/datasets/squad"
# 输入 yes 确认
```

### 示例 3: 只传输数据集中的某个文件夹

```bash
cd /home/ecs-user/fetch-huggingface
python3 main.py --url "https://huggingface.co/datasets/imagenet/tree/main/data/train"
```

### 示例 4: 续传失败的文件

```bash
# 如果传输中断，重新运行相同命令即可
# 工具会自动跳过已成功的文件
python3 main.py --config
```

---

## 🆘 常见问题

### Q: 如何中断传输？

A: 按 `Ctrl+C`。已传输的文件不会丢失，下次运行会自动续传。

### Q: 如何查看哪些文件失败了？

A: 查看 `transfer_results.json` 中的 `failed_list` 字段。

### Q: 如何清空日志？

A: `> transfer.log` 或 `rm transfer.log`

### Q: 传输速度慢怎么办？

A: 
1. 检查网络连接
2. 增加并发数（修改 `config.py` 中的 `max_workers`）
3. 确认 ECS 和 OSS 在同一区域

### Q: 磁盘空间不够怎么办？

A: 本工具使用流式传输，不需要磁盘空间。如果提示空间不足，检查是否有其他程序占用。

---

## 📁 文件说明

| 文件 | 说明 | 是否可修改 |
|------|------|-----------|
| `config.py` | 配置文件 | ✅ 可修改 |
| `main.py` | 主程序 | ❌ 不建议 |
| `utils.py` | 工具函数 | ❌ 不建议 |
| `hf_downloader.py` | HF 下载器 | ❌ 不建议 |
| `oss_uploader.py` | OSS 上传器 | ❌ 不建议 |
| `stream_transfer.py` | 流式传输核心 | ❌ 不建议 |
| `speed_test.py` | 速度测试 | ❌ 不建议 |
| `transfer.log` | 传输日志 | ✅ 可删除 |
| `transfer_results.json` | 传输结果 | ✅ 可删除 |

---

## 🎯 下一步

准备好了吗？

```bash
cd /home/ecs-user/fetch-huggingface
python3 main.py --config
```

输入 `yes`，开始传输！🚀

---

## 📞 需要帮助？

- 查看详细文档: `cat README.md`
- 查看使用指南: `cat USAGE_GUIDE.md`
- 查看日志: `tail -50 transfer.log`
- 运行测试: `python3 main.py --test`

