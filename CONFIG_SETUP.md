# 配置说明

## 快速开始

### 1. 配置阿里云 OSS 凭证

编辑 `config.py` 文件，填入你的阿里云 OSS 信息：

```python
OSS_CONFIG = {
    'access_key_id': 'YOUR_ACCESS_KEY_ID',        # 你的 AccessKey ID
    'access_key_secret': 'YOUR_ACCESS_KEY_SECRET', # 你的 AccessKey Secret
    'bucket_name': 'YOUR_BUCKET_NAME',             # 你的 Bucket 名称
    'endpoint': 'oss-cn-shanghai.aliyuncs.com',    # 根据你的区域修改
}
```

**获取 OSS 凭证**：
1. 登录阿里云控制台
2. 访问 AccessKey 管理页面
3. 创建或查看现有的 AccessKey
4. 记录 AccessKey ID 和 AccessKey Secret

**选择正确的 Endpoint**：
- 华东1（杭州）：`oss-cn-hangzhou.aliyuncs.com`
- 华东2（上海）：`oss-cn-shanghai.aliyuncs.com`
- 华北1（青岛）：`oss-cn-qingdao.aliyuncs.com`
- 华北2（北京）：`oss-cn-beijing.aliyuncs.com`
- 更多区域请查看[阿里云 OSS 文档](https://help.aliyun.com/document_detail/31837.html)

### 2. 配置数据集列表

在 `config.py` 中配置要传输的数据集：

```python
DATASETS = [
    {
        'name': 'PrismaX/SFE',          # Hugging Face 仓库名
        'type': 'folder',                # 'folder' 或 'repo'
        'path': 'images',                # 特定文件夹路径（type='folder' 时需要）
        'oss_prefix': 'huggingface/PrismaX_SFE_images',  # OSS 存储路径
    },
    {
        'name': 'AI4Math/MathVista',
        'type': 'repo',                  # 下载整个仓库
        'path': None,                    # type='repo' 时设为 None
        'oss_prefix': 'huggingface/AI4Math_MathVista',
    },
    # 添加更多数据集...
]
```

### 3. 安装依赖

```bash
pip3 install oss2 requests
```

### 4. 运行

```bash
# 测试模式（只列出文件，不传输）
python3 main.py --test

# 正式传输
python3 main.py --config
```

## 高级配置

### 调整性能参数

编辑 `config.py` 中的 `STREAM_CONFIG`：

```python
STREAM_CONFIG = {
    'chunk_size': 8192,              # 每次读取大小，网络好可增大到 16384
    'buffer_size': 10 * 1024 * 1024, # 缓冲区大小，内存够可增大到 50MB
    'max_workers': 3,                # 并发数，根据带宽调整（1-10）
    'retry_times': 3,                # 失败重试次数
}
```

### 使用不同的 HF 镜像

如果默认镜像不可用，可以修改：

```python
DEFAULT_MIRROR = 'official'  # 使用官方站点
# 或
DEFAULT_MIRROR = 'hf-mirror'  # 使用国内镜像
```

## 安全建议

⚠️ **重要**：不要将包含真实凭证的 `config.py` 提交到 Git 仓库！

建议使用环境变量或配置文件管理敏感信息：

```python
import os

OSS_CONFIG = {
    'access_key_id': os.environ.get('OSS_ACCESS_KEY_ID'),
    'access_key_secret': os.environ.get('OSS_ACCESS_KEY_SECRET'),
    'bucket_name': os.environ.get('OSS_BUCKET_NAME'),
    'endpoint': os.environ.get('OSS_ENDPOINT', 'oss-cn-shanghai.aliyuncs.com'),
}
```

## 故障排除

### 问题：上传失败

- 检查 OSS 凭证是否正确
- 检查 Bucket 是否存在
- 检查 Endpoint 是否匹配 Bucket 所在区域
- 查看 `transfer.log` 获取详细错误信息

### 问题：下载速度慢

- 尝试切换 HF 镜像
- 检查网络连接
- 考虑增加并发数（`max_workers`）

### 问题：内存不足

- 减小 `buffer_size`
- 减少 `max_workers`

## 更多文档

- [快速开始](QUICK_START.md)
- [使用指南](USAGE_GUIDE.md)
- [完整文档](README.md)

