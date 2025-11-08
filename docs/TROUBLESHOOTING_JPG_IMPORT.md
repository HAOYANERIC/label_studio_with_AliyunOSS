# Label Studio OSS 存储 JPG 导入失败问题排查

## 问题描述

在 Label Studio 中尝试从阿里云 OSS 同步 JPG 图片文件时，出现以下错误：

```
Error logs for s3 storage 2 in project 1 and job null:

It appears the job was failed because the last ping time is too old, and no 
traceback information is available.
This typically occurs if job was manually removed or workers reloaded unexpectedly.
```

日志中显示：
```
File "huggingface/AI4Math_MathVista/images/images/1.jpg" is not a JSON/JSONL/Parquet file. 
Only .json, .jsonl, and .parquet files can be processed.
If you're trying to import non-JSON data (images, audio, text, etc.), 
edit storage settings and enable "Tasks" import method
```

## 根本原因

云存储配置中的 `use_blob_urls` 参数被设置为 `false`，导致 Label Studio 将 OSS 中的文件视为任务定义文件（JSON/JSONL/Parquet），而不是直接的源文件（图片）。

### 两种导入模式对比

| 参数 | 值 | 模式 | 说明 |
|------|-----|------|------|
| `use_blob_urls` | `true` | **Tasks 模式** | 将每个 OSS 对象视为源文件（如图片、音频等） |
| `use_blob_urls` | `false` | **Annotations 模式** | 将 OSS 对象视为包含任务定义的 JSON/JSONL/Parquet 文件 |

## 解决方案

### 方法 1：通过数据库直接修改（推荐）

```bash
# 1. 查看当前配置
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "SELECT id, title, use_blob_urls, regex_filter FROM io_storages_s3importstorage WHERE project_id = 1;"

# 2. 更新配置（将 use_blob_urls 设置为 true）
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "UPDATE io_storages_s3importstorage SET use_blob_urls = true WHERE id = <storage_id>;"

# 3. 验证配置
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "SELECT id, title, use_blob_urls FROM io_storages_s3importstorage WHERE project_id = 1;"
```

### 方法 2：通过 Label Studio UI 修改

1. 进入 Label Studio Web 界面
2. 选择项目 → Settings → Cloud Storage
3. 点击要修改的存储配置
4. 在 "Treat every bucket object as a source file" 选项中：
   - ✅ **勾选此选项**（对应 `use_blob_urls = true`）- 用于导入图片、音频等文件
   - ❌ 不勾选（对应 `use_blob_urls = false`）- 用于导入 JSON/JSONL/Parquet 任务定义
5. 保存配置
6. 点击 "Sync Storage" 重新同步

## 问题排查步骤

### 1. 检查日志

```bash
# 查看 Label Studio 日志
sudo docker logs label-studio-app --tail 200

# 查找存储相关错误
sudo docker logs label-studio-app --tail 500 | grep -i "storage\|sync\|s3"
```

### 2. 检查存储配置

```bash
# 查询所有 S3 导入存储配置
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "SELECT id, title, use_blob_urls, regex_filter, prefix FROM io_storages_s3importstorage;"
```

### 3. 验证 OSS 连接

```bash
# 测试 OSS 连接（需要安装 ossutil）
ossutil ls oss://your-bucket-name/your-prefix/
```

## 常见错误模式

### 错误 1：use_blob_urls = false 导致的导入失败

**症状**：
- 错误信息：`File "xxx.jpg" is not a JSON/JSONL/Parquet file`
- JPG 文件无法导入

**解决**：
- 将 `use_blob_urls` 设置为 `true`

### 错误 2：regex_filter 不匹配

**症状**：
- 同步成功但没有任务被创建
- 日志中没有错误

**解决**：
- 检查 `regex_filter` 是否正确匹配文件名
- 例如：`.*\.jpg$` 匹配所有 .jpg 文件

### 错误 3：prefix 路径错误

**症状**：
- 同步成功但找不到文件
- 或者导入了错误的文件

**解决**：
- 检查 `prefix` 是否正确指向文件所在目录
- 注意：prefix 应该以 `/` 结尾（如果是目录）

## 配置示例

### 正确的 JPG 图片导入配置

```sql
-- 存储配置示例
INSERT INTO io_storages_s3importstorage (
    title,
    use_blob_urls,      -- true: 直接导入图片
    regex_filter,       -- 只匹配 .jpg 文件
    prefix,             -- 文件路径前缀
    bucket,
    region_name,
    s3_endpoint,
    aws_access_key_id,
    aws_secret_access_key,
    project_id
) VALUES (
    'My JPG Storage',
    true,                                    -- 关键：设置为 true
    '.*\.jpg$',                              -- 匹配所有 .jpg 文件
    'images/',                               -- 路径前缀
    'my-bucket',
    'oss-cn-hangzhou',
    'https://oss-cn-hangzhou.aliyuncs.com',
    'your-access-key',
    'your-secret-key',
    1
);
```

## 预防措施

1. **在创建云存储时仔细选择导入模式**
   - 图片/音频/视频 → 勾选 "Treat every bucket object as a source file"
   - JSON 任务定义 → 不勾选

2. **定期备份配置**
   ```bash
   # 导出存储配置
   sudo docker exec label-studio-postgres pg_dump -U labelstudio -d labelstudio \
     -t io_storages_s3importstorage > storage_config_backup.sql
   ```

3. **修改配置后测试**
   - 修改配置后，先用少量文件测试
   - 确认导入正常后再进行大规模同步

## 相关文档

- Label Studio 官方文档：https://labelstud.io/guide/storage.html
- 阿里云 OSS 文档：https://help.aliyun.com/product/31815.html

## 修复历史

- **2025-11-08 10:00**: 修复存储 ID 4 (BenchMark_HF_PrismaX_MSEarth_MCQ_PNG) 的 `use_blob_urls` 配置
  - 问题：`use_blob_urls = false` 导致 PNG 文件无法导入
  - 错误信息：`File "huggingface/PrismaX_MSEarth_MCQ/data/train-00000-of-00005/image_000000.png" is not a JSON/JSONL/Parquet file`
  - 解决：通过数据库将 `use_blob_urls` 更新为 `true`
  - 结果：PNG 文件可以正常导入

- **2025-11-08 09:56**: 修复存储 ID 2 (BenchMark_HF_AI4Math_MathVista_JPG) 的 `use_blob_urls` 配置
  - 问题：`use_blob_urls = false` 导致 JPG 文件无法导入
  - 解决：通过数据库将 `use_blob_urls` 更新为 `true`
  - 结果：JPG 文件可以正常导入

## 总结

**关键点**：
- ✅ `use_blob_urls = true` → 直接导入图片、音频等文件（Tasks 模式）
- ❌ `use_blob_urls = false` → 导入 JSON/JSONL/Parquet 任务定义（Annotations 模式）

**记住**：如果 JPG/PNG/音频文件无法导入，首先检查 `use_blob_urls` 是否为 `true`！

