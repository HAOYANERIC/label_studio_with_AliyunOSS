# parquet_processor.py 改进说明

## 改进日期
2025-11-08

## 改进内容

### 1. 图片识别和提取逻辑优化

#### 问题
原代码对图片格式的判断过于复杂，包含了多种不必要的分支（URL、base64等），而实际数据中 `image` 字段是固定的 dict 格式。

#### 解决方案
- **简化主流程**：根据 `extract_images.py` 的验证结果，优先处理 dict 格式（`{'bytes': b'...', 'path': None}`）
- **可靠的格式检测**：使用文件头（magic number）判断图片格式，而不是依赖文件扩展名
- **保留原始数据**：PNG/JPG/GIF/WEBP 等格式直接使用原始 bytes，不进行转换（避免质量损失和额外开销）
- **兼容性保留**：保留 URL 和 base64 的处理分支，以支持其他可能的数据集

#### 具体改进

**原代码问题**：
```python
# 默认转换为 jpg
image_extension = 'jpg'

# 复杂的格式判断逻辑，多次尝试不同列
if isinstance(image_field, str):
    # 尝试从其他列获取...
```

**改进后**：
```python
# 默认为 png（根据实际数据）
image_extension = 'png'

# 直接处理 dict 格式
if isinstance(image_field, dict) and 'bytes' in image_field:
    image_bytes = image_field['bytes']
    
    # 验证 bytes 有效性
    if not isinstance(image_bytes, bytes) or len(image_bytes) == 0:
        logger.warning(f"跳过（无效的bytes数据）")
        continue
    
    # 使用文件头判断格式（最可靠）
    if image_bytes[:4] == b'\x89PNG':
        image_extension = 'png'
        image_data = image_bytes  # 直接使用，不转换
    elif image_bytes[:2] == b'\xff\xd8':
        image_extension = 'jpg'
        image_data = image_bytes
    # ... 其他格式
```

### 2. 内存管理优化

#### 已有的内存安全措施
✅ **分批读取**：使用 `iter_batches` 逐批读取数据，避免一次性加载整个文件
```python
batch_size = PROCESS_CONFIG['batch_size']  # 默认 20
for batch in parquet_file.iter_batches(batch_size=batch_size, columns=columns_to_read):
    df_batch = batch.to_pandas()
    # 处理批次...
```

✅ **批次后清理**：每个批次处理完后立即删除
```python
# 清理当前批次的内存
del df_batch
del batch
```

#### 新增的内存优化

✅ **记录级清理**：每条记录处理完后立即释放图片数据
```python
# 上传图片
if image_data:
    image_oss_key = f"{upload_prefix}{image_filename}.{image_extension}"
    if self.upload_image_to_oss(image_data, image_oss_key):
        success_count += 1
    
    # 立即释放图片数据内存
    del image_data
    if 'image_bytes' in locals():
        del image_bytes
```

✅ **异常安全清理**：使用 finally 确保变量被清理
```python
try:
    # 处理逻辑...
except Exception as e:
    logger.error(f"处理记录失败: {e}", exc_info=True)
    fail_count += 1
finally:
    # 确保每条记录处理完后释放内存
    if 'image_field' in locals():
        del image_field
```

✅ **进度日志**：每批次完成后记录进度，便于监控
```python
# 每处理一批后记录进度
logger.info(f"批次完成 - 当前成功: {success_count}, 失败: {fail_count}")
```

### 3. 文件清理机制

#### 临时文件清理
✅ **下载的 parquet 文件**：处理完后立即删除
```python
# 6. 删除本地parquet文件（保留OSS文件不删除）
logger.info(f"删除本地临时文件: {local_file}")
local_file.unlink()
logger.info(f"保留OSS原始文件: {oss_key}")
```

#### 图片数据清理
✅ **不保存本地图片**：图片数据直接从内存上传到 OSS，不写入磁盘
- 避免磁盘空间占用
- 避免需要清理本地图片文件
- 提高处理速度

### 4. 配置优化建议

#### 当前配置（config.py）
```python
PROCESS_CONFIG = {
    'max_file_size': 4 * 1024 * 1024 * 1024,  # 4GB 限制
    'temp_dir': '/tmp/parquet_processing',
    'batch_size': 20,  # 每批处理的记录数
}
```

#### 内存使用估算
- 每张图片平均大小：~1MB
- 每批 20 条记录：~20MB
- 加上 DataFrame 开销：~30-40MB/批次
- 总内存峰值：<100MB（非常安全）

#### 调优建议
- **内存充足**：可以增加 `batch_size` 到 50-100，提高处理速度
- **内存紧张**：可以降低 `batch_size` 到 10，降低内存使用
- **大图片数据集**：如果图片平均大小 >5MB，建议 `batch_size` 设为 5-10

## 测试验证

### 测试脚本
提供了 `test_processor.py` 用于测试：
```bash
python test_processor.py
```

该脚本会：
1. 处理第一个 parquet 文件的前 10 条记录
2. 验证图片提取和上传功能
3. 检查内存清理是否正常

### 预期结果
```
INFO - 处理批次 [1-10/总数]
INFO - [1/总数] 处理图片: N007729.png (578556 bytes)
INFO - 上传成功: huggingface/.../N007729.png
...
INFO - 批次完成 - 当前成功: 10, 失败: 0
INFO - 处理完成 - 成功: 10, 失败: 0
```

## 总结

### 主要改进
1. ✅ **图片识别逻辑**：简化并优化，基于实际数据格式
2. ✅ **内存安全**：三层清理机制（记录级、批次级、异常安全）
3. ✅ **文件清理**：及时删除临时文件，不保存中间图片
4. ✅ **性能优化**：避免不必要的格式转换，直接使用原始数据

### 内存使用特点
- **分批读取**：不会一次性加载整个文件
- **即时清理**：处理完立即释放内存
- **无磁盘缓存**：图片直接上传，不写磁盘
- **可控峰值**：通过 batch_size 控制内存峰值

### 适用场景
- ✅ 大型 parquet 文件（GB 级别）
- ✅ 大量图片记录（数千到数万条）
- ✅ 内存受限环境（<2GB 可用内存）
- ✅ 长时间运行任务（小时级别）

## 注意事项

1. **OSS 配置**：确保 OSS 凭证有效且有上传权限
2. **网络稳定**：上传大量图片需要稳定的网络连接
3. **磁盘空间**：临时目录需要足够空间存放下载的 parquet 文件
4. **监控日志**：关注日志中的成功/失败计数，及时发现问题

