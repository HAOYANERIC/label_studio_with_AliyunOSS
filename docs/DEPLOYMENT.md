# 部署指南

本文档说明如何在新环境中部署和恢复此项目。

## 📋 前置要求

### 系统要求

- Linux/macOS/Windows
- Python 3.7+
- 至少 512MB 可用内存（推荐 1GB+）
- 网络连接（用于下载 Parquet 文件和上传到 OSS）

### 账号要求

- 阿里云账号
- OSS Bucket（已创建）
- AccessKey ID 和 AccessKey Secret

---

## 🚀 快速部署

### 步骤 1：克隆仓库

```bash
git clone https://github.com/HAOYANERIC/label_studio_with_AliyunOSS.git
cd label_studio_with_AliyunOSS
git checkout tranfer-PQT2JPG  # 切换到工具分支
```

### 步骤 2：安装依赖

```bash
pip install -r requirements.txt
```

或使用虚拟环境：

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 步骤 3：配置

```bash
# 复制配置模板
cp config.example.py config.py

# 编辑配置文件
vim config.py  # 或使用其他编辑器
```

在 `config.py` 中填入：

```python
# 阿里云 OSS 配置
OSS_CONFIG = {
    'access_key_id': 'YOUR_ACCESS_KEY_ID',  # 你的 AccessKey ID
    'access_key_secret': 'YOUR_ACCESS_KEY_SECRET',  # 你的 AccessKey Secret
    'bucket_name': 'YOUR_BUCKET_NAME',  # 你的 Bucket 名称
    'endpoint': 'oss-cn-shanghai.aliyuncs.com',  # 你的 Endpoint
}

# 目标目录列表
TARGET_DIRECTORIES = [
    'huggingface/your_dataset/data/',
    # 添加更多目录...
]
```

### 步骤 4：测试

```bash
# 测试单个文件
python extract_images.py
```

### 步骤 5：运行

```bash
# 前台运行（测试用）
python process_all_files.py

# 或后台运行（生产环境）
nohup python process_all_files.py > process_all.log 2>&1 &

# 查看状态
./check_status.sh
```

---

## 🔧 详细配置说明

### OSS 配置

| 参数 | 说明 | 示例 |
|------|------|------|
| `access_key_id` | AccessKey ID | `LTAI5t...` |
| `access_key_secret` | AccessKey Secret | `01XkVP...` |
| `bucket_name` | Bucket 名称 | `my-bucket` |
| `endpoint` | OSS Endpoint | `oss-cn-shanghai.aliyuncs.com` |

**获取 AccessKey：**
1. 登录阿里云控制台
2. 鼠标悬停在右上角头像
3. 点击 "AccessKey 管理"
4. 创建或查看 AccessKey

**Endpoint 列表：**
- 华东1（杭州）：`oss-cn-hangzhou.aliyuncs.com`
- 华东2（上海）：`oss-cn-shanghai.aliyuncs.com`
- 华北1（青岛）：`oss-cn-qingdao.aliyuncs.com`
- 华北2（北京）：`oss-cn-beijing.aliyuncs.com`
- 华南1（深圳）：`oss-cn-shenzhen.aliyuncs.com`

### 处理配置

| 参数 | 说明 | 默认值 | 推荐值 |
|------|------|--------|--------|
| `max_file_size` | 最大文件大小（字节） | 4GB | 根据需求调整 |
| `temp_dir` | 临时目录 | `/tmp/parquet_processing` | 确保有足够空间 |
| `image_quality` | JPG 质量 | 95 | 85-95 |
| `timeout` | 下载超时（秒） | 30 | 30-60 |
| `retry_times` | 重试次数 | 3 | 3-5 |
| `batch_size` | 批处理大小 | 20 | 见下表 |

**batch_size 推荐值：**

| 服务器内存 | 推荐值 |
|-----------|--------|
| 512MB | 2-5 |
| 1GB | 5-10 |
| 2GB | 10-20 |
| 4GB+ | 20-50 |

---

## 📦 依赖说明

### requirements.txt

```
oss2>=2.17.0
pyarrow>=12.0.0
Pillow>=9.0.0
requests>=2.28.0
```

### 依赖作用

- **oss2**: 阿里云 OSS Python SDK
- **pyarrow**: 高效的 Parquet 文件处理
- **Pillow**: 图片处理和格式转换
- **requests**: HTTP 请求和文件下载

---

## 🔐 安全建议

### 1. 保护配置文件

```bash
# 设置配置文件权限（仅所有者可读写）
chmod 600 config.py
```

### 2. 使用环境变量（可选）

创建 `.env` 文件：

```bash
OSS_ACCESS_KEY_ID=YOUR_ACCESS_KEY_ID
OSS_ACCESS_KEY_SECRET=YOUR_ACCESS_KEY_SECRET
OSS_BUCKET_NAME=YOUR_BUCKET_NAME
OSS_ENDPOINT=oss-cn-shanghai.aliyuncs.com
```

修改 `config.py` 读取环境变量：

```python
import os
from dotenv import load_dotenv

load_dotenv()

OSS_CONFIG = {
    'access_key_id': os.getenv('OSS_ACCESS_KEY_ID'),
    'access_key_secret': os.getenv('OSS_ACCESS_KEY_SECRET'),
    'bucket_name': os.getenv('OSS_BUCKET_NAME'),
    'endpoint': os.getenv('OSS_ENDPOINT'),
}
```

需要安装 `python-dotenv`：

```bash
pip install python-dotenv
```

### 3. 使用 RAM 子账号

推荐创建专门的 RAM 子账号，只授予必要的 OSS 权限：

- `oss:PutObject` - 上传文件
- `oss:GetObject` - 下载文件
- `oss:ListObjects` - 列出文件

---

## 🐳 Docker 部署（可选）

### 创建 Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 设置权限
RUN chmod +x check_status.sh

# 默认命令
CMD ["python", "process_all_files.py"]
```

### 构建和运行

```bash
# 构建镜像
docker build -t parquet-processor .

# 运行容器
docker run -d \
  --name parquet-processor \
  -v $(pwd)/config.py:/app/config.py:ro \
  -v $(pwd)/logs:/app/logs \
  parquet-processor

# 查看日志
docker logs -f parquet-processor
```

---

## 🔄 版本恢复

### 从 GitHub 恢复特定版本

```bash
# 查看所有版本
git log --oneline

# 恢复到特定版本
git checkout <commit-hash>

# 或创建新分支
git checkout -b restore-version <commit-hash>
```

### 备份当前配置

在升级或恢复前，备份当前配置：

```bash
# 备份配置
cp config.py config.py.backup

# 备份日志
cp process_all.log process_all.log.backup
```

---

## 🧪 验证部署

### 1. 检查依赖

```bash
python -c "import oss2, pyarrow, PIL, requests; print('所有依赖已安装')"
```

### 2. 检查配置

```bash
python -c "from config import OSS_CONFIG; print('配置文件正常')"
```

### 3. 测试 OSS 连接

```bash
python -c "
import oss2
from config import OSS_CONFIG
auth = oss2.Auth(OSS_CONFIG['access_key_id'], OSS_CONFIG['access_key_secret'])
bucket = oss2.Bucket(auth, OSS_CONFIG['endpoint'], OSS_CONFIG['bucket_name'])
print('OSS 连接成功')
"
```

### 4. 运行测试

```bash
python extract_images.py
```

---

## 📊 监控和维护

### 日志管理

```bash
# 查看实时日志
tail -f process_all.log

# 查看错误
grep ERROR process_all.log

# 统计处理数量
grep -c "上传成功" process_all.log

# 日志轮转（可选）
logrotate -f /etc/logrotate.d/parquet-processor
```

### 定期清理

```bash
# 清理临时文件
rm -rf /tmp/parquet_processing/*

# 清理旧日志
find . -name "*.log.backup" -mtime +30 -delete
```

### 定时任务（可选）

使用 cron 定时运行：

```bash
# 编辑 crontab
crontab -e

# 添加定时任务（每天凌晨 2 点运行）
0 2 * * * cd /path/to/tranfer-PQT2JPG && python process_all_files.py >> process_all.log 2>&1
```

---

## 🆘 故障排除

### 问题 1：导入错误

```
ModuleNotFoundError: No module named 'oss2'
```

**解决：**
```bash
pip install -r requirements.txt
```

### 问题 2：权限错误

```
PermissionError: [Errno 13] Permission denied: '/tmp/parquet_processing'
```

**解决：**
```bash
mkdir -p /tmp/parquet_processing
chmod 755 /tmp/parquet_processing
```

### 问题 3：OSS 连接失败

```
oss2.exceptions.NoSuchBucket
```

**解决：**
1. 检查 bucket_name 是否正确
2. 检查 endpoint 是否匹配 bucket 所在区域
3. 检查 AccessKey 是否有权限

### 问题 4：内存不足

```
Killed
```

**解决：**
降低 `batch_size` 在 `config.py` 中：
```python
PROCESS_CONFIG = {
    'batch_size': 5,  # 降低批处理大小
}
```

---

## 📞 获取帮助

### 文档

- [快速开始](QUICK_START.md)
- [详细使用指南](HOW_TO_USE.md)
- [测试指南](TESTING_GUIDE.md)

### 检查日志

```bash
# 查看最新日志
tail -50 process_all.log

# 查看错误详情
grep -A 10 ERROR process_all.log
```

---

## ✅ 部署检查清单

- [ ] Python 3.7+ 已安装
- [ ] 依赖包已安装（`pip install -r requirements.txt`）
- [ ] 配置文件已创建（`config.py`）
- [ ] OSS 配置已填写
- [ ] 目标目录已配置
- [ ] 临时目录有足够空间
- [ ] 测试运行成功（`python extract_images.py`）
- [ ] 日志正常输出
- [ ] OSS 上传成功

---

**部署完成后，请参考 [QUICK_START.md](QUICK_START.md) 开始使用！** 🚀

