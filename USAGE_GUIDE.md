# 使用指南

## 📊 测试结果总结

### 连接测试（已完成 ✅）

```
✅ OSS 连接成功
   - Bucket: gen-benchmark
   - 区域: 华东2（上海）
   - 上传速度: 2.83 MB/s

✅ Hugging Face 镜像连接成功
   - 镜像: hf-mirror.com
   - 下载速度: 6.18 KB/s（小文件测试）
   - 官方站点: 无法访问（国内网络限制）

✅ 数据集文件列表测试成功
```

### 配置的数据集信息

#### 数据集 1: PrismaX/SFE (images 文件夹)
- 📁 文件数量: **1,000 个**
- 📦 总大小: **49.49 MB**
- 📂 文件类型: PNG 图片
- ⏱️ 预计传输时间: **约 17 分钟** (按 3 MB/s 计算)

#### 数据集 2: AI4Math/MathVista (整个仓库)
- 📁 文件数量: **8 个**
- 📦 总大小: **1.63 GB**
- 📂 主要文件:
  - images.zip: 826 MB
  - test parquet 文件: 710 MB
  - testmini parquet: 135 MB
- ⏱️ 预计传输时间: **约 9 分钟** (按 3 MB/s 计算)

**总计: 1,008 个文件，约 1.68 GB，预计总时间: 26 分钟**

---

## 🚀 开始使用

### 方式一：测试模式（推荐先运行）

```bash
cd /home/ecs-user/fetch-huggingface

# 列出文件信息，不实际传输
python3 main.py --test
```

**作用**: 查看将要传输的文件列表和大小，确认无误后再正式传输。

---

### 方式二：从配置文件传输

```bash
cd /home/ecs-user/fetch-huggingface

# 传输配置文件中的所有数据集
python3 main.py --config
```

**当前配置**:
- PrismaX/SFE/images → OSS: huggingface/PrismaX_SFE_images
- AI4Math/MathVista → OSS: huggingface/AI4Math_MathVista

**特点**:
- ✅ 自动批量处理多个数据集
- ✅ 断点续传（已存在的文件会自动跳过）
- ✅ 并发传输（同时 3 个文件）
- ✅ 详细日志记录

---

### 方式三：从 URL 传输单个数据集

```bash
# 示例 1: 传输整个仓库
python3 main.py --url "https://huggingface.co/datasets/AI4Math/MathVista"

# 示例 2: 传输特定文件夹
python3 main.py --url "https://huggingface.co/datasets/PrismaX/SFE/tree/main/images"

# 示例 3: 自定义 OSS 路径
python3 main.py --url "https://huggingface.co/datasets/mnist" \
                --oss-prefix "my_datasets/mnist"
```

---

### 方式四：交互式模式

```bash
python3 main.py --interactive
```

**功能**:
1. 逐个添加数据集 URL
2. 查看待传输列表
3. 删除不需要的数据集
4. 一键开始传输

---

## 📝 添加更多数据集

### 方法 1: 修改配置文件

编辑 `config.py`，在 `DATASETS` 列表中添加：

```python
DATASETS = [
    # 现有的数据集...
    
    # 添加新数据集
    {
        'name': 'username/dataset-name',  # HF 仓库名称
        'type': 'repo',                    # 'repo' 或 'folder'
        'path': None,                      # 文件夹路径（repo 类型填 None）
        'oss_prefix': 'huggingface/username_dataset-name',  # OSS 存储路径
    },
]
```

### 方法 2: 使用命令行

```bash
# 直接通过 URL 传输，不需要修改配置文件
python3 main.py --url "https://huggingface.co/datasets/username/dataset-name"
```

---

## 🎯 实用场景

### 场景 1: 下载整个数据集仓库

```bash
python3 main.py --url "https://huggingface.co/datasets/squad"
```

### 场景 2: 只下载数据集中的图片文件夹

```bash
python3 main.py --url "https://huggingface.co/datasets/username/dataset/tree/main/images"
```

### 场景 3: 批量下载多个数据集

1. 编辑 `config.py`，添加所有需要的数据集
2. 运行 `python3 main.py --config`
3. 等待传输完成

### 场景 4: 续传失败的文件

如果传输中断，只需重新运行相同的命令：

```bash
# 工具会自动跳过已成功的文件，只传输失败的
python3 main.py --config
```

---

## 📊 监控传输进度

### 实时进度

传输过程中会显示实时进度：

```
进度: 45/100 文件 | 1.2GB/3.5GB | 2.3 MB/s | 耗时: 8.5分钟 | 失败: 0
```

### 查看日志

```bash
# 实时查看日志
tail -f transfer.log

# 查看最后 50 行
tail -50 transfer.log

# 搜索错误
grep ERROR transfer.log
```

### 查看传输结果

```bash
# 传输完成后，查看详细统计
cat transfer_results.json | python3 -m json.tool
```

---

## ⚙️ 性能调优

### 调整并发数

编辑 `config.py`:

```python
STREAM_CONFIG = {
    'max_workers': 5,  # 增加到 5 个并发（根据带宽调整）
    ...
}
```

**建议**:
- 小文件多：增加并发数（5-10）
- 大文件多：减少并发数（2-3）
- 网络不稳定：减少并发数（1-2）

### 检查磁盘空间

```bash
# 查看磁盘使用情况
df -h

# 查看当前目录大小
du -sh /home/ecs-user/fetch-huggingface
```

**注意**: 本工具使用流式传输，几乎不占用磁盘空间（只有日志文件）。

---

## 🔍 故障排除

### 问题 1: 连接超时

**症状**: `Connection timeout` 或 `Max retries exceeded`

**解决**:
1. 检查 ECS 网络连接
2. 确认使用的是 hf-mirror.com（而非官方站点）
3. 增加重试次数（修改 `config.py` 中的 `retry_times`）

### 问题 2: OSS 上传失败

**症状**: `Upload failed` 或 `Access denied`

**解决**:
1. 检查 OSS AccessKey 是否正确
2. 确认用户有 `AliyunOSSFullAccess` 权限
3. 检查 Bucket 名称和 Endpoint 是否正确

### 问题 3: 部分文件传输失败

**症状**: 传输完成但有失败文件

**解决**:
1. 查看 `transfer_results.json` 中的 `failed_list`
2. 查看 `transfer.log` 中的错误详情
3. 重新运行相同命令（自动续传失败文件）

### 问题 4: 磁盘空间不足

**症状**: `No space left on device`

**解决**:
1. 清理日志文件: `> transfer.log`
2. 本工具不应占用大量磁盘（流式传输）
3. 检查是否有其他程序占用磁盘

---

## 🔒 安全建议

1. **不要泄露 AccessKey**
   - 不要将 `config.py` 上传到公开仓库
   - 定期轮换 AccessKey

2. **使用 RAM 子账号**
   - 当前配置已使用子账号 ✅
   - 权限: AliyunOSSFullAccess

3. **网络安全**
   - ECS 和 OSS 在同一区域（上海）✅
   - 使用内网 Endpoint 可以更快更安全

4. **访问控制**
   - 限制 Bucket 的访问权限
   - 定期审计 OSS 访问日志

---

## 📈 性能基准

基于当前 ECS 的测试结果：

| 项目 | 速度 | 说明 |
|------|------|------|
| OSS 上传 | 2.83 MB/s | 测试 1MB 数据 |
| HF 镜像下载 | 6.18 KB/s | 测试小文件（README） |
| 预期综合速度 | 2-3 MB/s | 受限于下载和上传较慢的一方 |

**实际速度可能受以下因素影响**:
- 网络波动
- 文件大小
- 并发数量
- HF 镜像站点负载
- OSS 区域和网络

---

## 💡 高级用法

### 1. 只下载某个分支

修改 `config.py`:

```python
{
    'name': 'username/dataset',
    'type': 'repo',
    'path': None,
    'branch': 'dev',  # 指定分支
    'oss_prefix': 'huggingface/dataset_dev',
}
```

### 2. 使用不同的镜像站点

修改 `config.py`:

```python
HF_MIRRORS = {
    'custom': 'https://your-mirror.com',
    ...
}

DEFAULT_MIRROR = 'custom'
```

### 3. 并发控制

```python
# 创建自定义传输器
from stream_transfer import StreamTransfer

transfer = StreamTransfer(
    mirror='hf-mirror',
    skip_existing=True,
    max_workers=5  # 自定义并发数
)

# 传输单个数据集
stats = transfer.transfer_repo(
    repo_name='username/dataset',
    oss_prefix='my_path',
    path=None
)
```

### 4. 批量传输自定义列表

```python
my_datasets = [
    {'name': 'dataset1', 'type': 'repo', 'path': None, 'oss_prefix': 'path1'},
    {'name': 'dataset2', 'type': 'folder', 'path': 'images', 'oss_prefix': 'path2'},
]

transfer.transfer_batch(my_datasets)
```

---

## 📞 获取帮助

```bash
# 查看帮助信息
python3 main.py --help

# 查看日志
cat transfer.log

# 查看最近的错误
grep -A 5 ERROR transfer.log | tail -20
```

---

## ✅ 准备开始传输的检查清单

在开始正式传输前，请确认：

- [ ] 已运行速度测试 (`python3 speed_test.py`) ✅
- [ ] 已运行测试模式 (`python3 main.py --test`) ✅
- [ ] OSS 连接正常
- [ ] HF 镜像连接正常
- [ ] 配置文件中的数据集列表正确
- [ ] OSS 路径前缀合适
- [ ] 磁盘空间充足（日志文件用）
- [ ] 了解预计传输时间
- [ ] 准备好监控日志文件

**全部确认后，运行**:

```bash
cd /home/ecs-user/fetch-huggingface
python3 main.py --config
```

---

## 🎉 开始传输！

一切就绪，现在你可以：

```bash
# 方式 1: 先测试（推荐）
python3 main.py --test

# 方式 2: 确认后开始传输
python3 main.py --config

# 或者使用交互式模式
python3 main.py --interactive
```

祝传输顺利！ 🚀

