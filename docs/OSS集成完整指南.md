# Label Studio 阿里云 OSS 集成完整指南

本文档整合了 Label Studio 与阿里云 OSS 集成过程中遇到的所有问题及解决方案。

---

## 📋 目录

1. [快速开始](#快速开始)
2. [问题与解决方案](#问题与解决方案)
3. [配置说明](#配置说明)
4. [故障排查](#故障排查)
5. [技术细节](#技术细节)

---

## 🚀 快速开始

### 前提条件

- ✅ Label Studio 已部署（Docker）
- ✅ 阿里云 OSS Bucket 已创建
- ✅ RAM 用户具有 OSS 读取权限

### 配置步骤

1. **在 Label Studio 中添加云存储**
   - 访问：http://your-server:8080
   - 导航：项目 → Settings → Cloud Storage → Add Source Storage
   - 选择：Amazon S3

2. **填写配置信息**
   ```
   Storage Type:          Amazon S3
   Bucket Name:           your-bucket-name
   Region Name:           us-east-1
   S3 Endpoint:           https://oss-cn-shanghai.aliyuncs.com
   Access Key ID:         YOUR_ACCESS_KEY_ID  # 请替换为您的 AccessKey ID
   Secret Access Key:     YOUR_SECRET_ACCESS_KEY  # 请替换为您的 Secret Key
   
   ☑️ Use pre-signed URLs
   ☑️ Treat every bucket object as a source file
   ```

3. **配置 CORS（重要！）**
   - 参考：[OSS_CORS配置指南.md](./OSS_CORS配置指南.md)
   - 在阿里云 OSS 控制台配置跨域规则

4. **测试并同步**
   - 点击 "Test Connection" 验证连接
   - 点击 "Sync Storage" 同步文件

---

## 🔧 问题与解决方案

### 问题 1: SecondLevelDomainForbidden (403 错误)

**错误信息**：
```
SecondLevelDomainForbidden: Please use virtual hosted style to access
403 Forbidden when calling HeadBucket operation
```

**原因**：Label Studio 使用路径样式访问 OSS，但阿里云要求虚拟托管样式。

**解决方案**：

1. 修改 `docker-compose.yml`，添加环境变量：
   ```yaml
   label-studio:
     environment:
       - AWS_S3_ADDRESSING_STYLE=virtual
   ```

2. 修补 Label Studio 源码（`/label-studio/label_studio/io_storages/s3/utils.py`）：
   ```python
   # 在 get_client_and_resource() 函数中
   addressing_style = os.environ.get('AWS_S3_ADDRESSING_STYLE', 'auto')
   boto_config = Config(
       signature_version='s3v4',
       s3={'addressing_style': addressing_style}
   )
   client = session.client('s3', config=boto_config, **settings_dict)
   resource = session.resource('s3', config=boto_config, **settings_dict)
   ```

3. 重启容器：
   ```bash
   docker compose restart label-studio
   ```

**详细脚本**：使用 `/home/ecs-user/label-studio-deploy/scripts/patch_label_studio.sh`

---

### 问题 2: 域名验证错误 (aliyuncs.com)

**错误信息**：
```
S3StorageError: Debugging info is not available for s3 endpoints on domain: aliyuncs.com
```

**原因**：Label Studio 对 S3 端点域名进行严格验证，`aliyuncs.com` 不在白名单中。

**解决方案**：

修补源码（`/label-studio/label_studio/io_storages/s3/utils.py`，第 179 行）：
```python
# 注释掉严格的域名验证
# raise S3StorageError(...)
pass  # 跳过阿里云域名验证
```

**详细脚本**：使用 `/home/ecs-user/label-studio-deploy/scripts/fix_aliyuncs_domain.sh`

---

### 问题 3: UnsupportedFileFormatError

**错误信息**：
```
UnsupportedFileFormatError: File "xxx.jpg" is not a JSON/JSONL/Parquet file
```

**原因**：数据库中 `use_blob_urls` 字段设置为 `false`，Label Studio 只接受 JSON 格式的任务定义文件。

**解决方案**：

```bash
# 更新数据库配置
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio \
  -c "UPDATE io_storages_s3importstorage SET use_blob_urls = true WHERE id = 1;"

# 重启应用
sudo docker restart label-studio-app
```

---

### 问题 4: CORS 跨域错误

**错误信息**：浏览器控制台显示 CORS 错误，图片无法加载

**原因**：OSS 未配置 CORS 规则，浏览器阻止跨域请求。

**解决方案**：

参考详细文档：[OSS_CORS配置指南.md](./OSS_CORS配置指南.md)

简要步骤：
1. 登录阿里云 OSS 控制台
2. 选择 Bucket → 权限管理 → 跨域设置（CORS）
3. 创建规则，允许来源 `*`，方法 `GET, HEAD`
4. 保存并刷新 Label Studio 页面

---

## 📝 配置说明

### Label Studio 云存储配置

| 参数 | 值 | 说明 |
|------|----|----|
| Storage Type | Amazon S3 | OSS 兼容 S3 API |
| Bucket Name | your-bucket | OSS Bucket 名称 |
| Region Name | us-east-1 | 固定值，OSS 不使用 |
| S3 Endpoint | https://oss-cn-region.aliyuncs.com | 必须带 https:// |
| Access Key ID | YOUR_ACCESS_KEY_ID | RAM 用户 AK |
| Secret Access Key | YOUR_SECRET_ACCESS_KEY | RAM 用户 SK |
| Use pre-signed URLs | ☑️ 勾选 | 使用签名 URL |
| Treat every bucket object as a source file | ☑️ 勾选 | 每个文件作为任务 |

### 导入设置

| 参数 | 建议值 | 说明 |
|------|-------|------|
| File Filter Regex | `.*\.jpg$` | 只导入 JPG 文件 |
| Bucket Prefix | `folder/` | 指定文件夹（可选） |
| Scan sub-folders | ☑️ 勾选 | 递归扫描子文件夹 |

---

## 🔍 故障排查

### 查看日志

```bash
# Label Studio 应用日志
sudo docker logs label-studio-app --tail 100 -f

# PostgreSQL 日志
sudo docker logs label-studio-postgres --tail 50
```

### 验证环境变量

```bash
sudo docker exec label-studio-app env | grep AWS
# 应输出: AWS_S3_ADDRESSING_STYLE=virtual
```

### 验证修补是否生效

```bash
sudo docker exec label-studio-app grep "PATCHED\|addressing_style" \
  /label-studio/label_studio/io_storages/s3/utils.py
```

### 测试 OSS 连接

```bash
cd /home/ecs-user/label-studio-deploy/scripts
python3 test_oss_connection.py
```

### 检查数据库配置

```bash
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio \
  -c "SELECT id, bucket, use_blob_urls, regex_filter FROM io_storages_s3importstorage;"
```

---

## 🎓 技术细节

### 虚拟托管样式 vs 路径样式

**路径样式**（阿里云不支持）：
```
https://oss-cn-shanghai.aliyuncs.com/bucket-name/path/to/file.jpg
```

**虚拟托管样式**（阿里云要求）：
```
https://bucket-name.oss-cn-shanghai.aliyuncs.com/path/to/file.jpg
```

### boto3 配置原理

Label Studio 使用 boto3 库访问 S3 兼容存储。关键配置：

```python
from boto3.session import Config

# 必须明确指定 addressing_style
config = Config(
    signature_version='s3v4',
    s3={'addressing_style': 'virtual'}
)

client = boto3.client('s3', config=config, endpoint_url='...')
```

### 为什么环境变量不够？

虽然设置了 `AWS_S3_ADDRESSING_STYLE=virtual`，但 boto3 不会自动读取。必须在代码中创建 `Config` 对象时明确指定。

---

## 📊 验证清单

配置完成后，确认以下项目：

- [ ] 环境变量 `AWS_S3_ADDRESSING_STYLE=virtual` 已设置
- [ ] 源码修补已应用
- [ ] CORS 规则已配置
- [ ] Test Connection 显示成功
- [ ] Sync Storage 不报错
- [ ] 数据库 `use_blob_urls = true`
- [ ] 任务列表中出现文件
- [ ] 图片在浏览器中正常显示

---

## 📚 相关文档

- [OSS_CORS配置指南.md](./OSS_CORS配置指南.md) - CORS 配置详细步骤
- [故障排查手册.md](./故障排查手册.md) - 常见问题解决方案
- [阿里云 OSS S3 API 文档](https://help.aliyun.com/document_detail/64919.html)
- [Label Studio 云存储文档](https://labelstud.io/guide/storage.html)

---

## 🔄 如何在新环境中部署

### 1. 准备 docker-compose.yml

```yaml
services:
  label-studio:
    image: heartexlabs/label-studio:latest
    environment:
      - AWS_S3_ADDRESSING_STYLE=virtual  # 关键配置
      - DJANGO_DB=default
      # ... 其他环境变量
```

### 2. 启动服务

```bash
docker compose up -d
```

### 3. 应用源码修补

```bash
cd /home/ecs-user/label-studio-deploy/scripts
bash patch_label_studio.sh
bash fix_aliyuncs_domain.sh
```

### 4. 配置云存储

按照上面的配置说明在 Web 界面配置。

### 5. 配置 CORS

在阿里云控制台配置 CORS 规则。

---

**文档版本**: 2.0  
**最后更新**: 2025-11-06  
**维护者**: DevOps Team

如有问题，请查看故障排查章节或联系技术支持。

