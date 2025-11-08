# Image 字段格式分析

## 格式说明

在 parquet 文件中，`image` 字段的格式如下：

### 数据类型
- **类型**: `dict` (Python 字典)
- **结构**:
  ```python
  {
      'bytes': <bytes>,  # PNG 图片的二进制数据
      'path': None       # 文件路径（通常为 None）
  }
  ```

### 详细说明

1. **`bytes` 字段**:
   - 类型: `bytes` (Python bytes 对象)
   - 内容: PNG 图片的完整二进制数据
   - 文件头: `\x89PNG` (PNG 文件的魔数/签名)
   - 可以直接保存为 `.png` 文件

2. **`path` 字段**:
   - 类型: `None` 或 `str`
   - 内容: 图片文件的路径（如果存在）
   - 在大多数情况下为 `None`

## 转换方法

### 方法 1: 直接提取 bytes 并保存

```python
import json

# 从 parquet 读取数据
# image_data 是 dict 类型
image_data = row['image']

# 提取 bytes
if isinstance(image_data, dict) and 'bytes' in image_data:
    image_bytes = image_data['bytes']
    
    # 保存为 PNG 文件
    with open('output.png', 'wb') as f:
        f.write(image_bytes)
```

### 方法 2: 转换为 Base64（用于 JSON/Web）

```python
import base64

# 提取 bytes
image_bytes = image_data['bytes']

# 转换为 base64
base64_str = base64.b64encode(image_bytes).decode('utf-8')

# 可以用于 data URL
data_url = f"data:image/png;base64,{base64_str}"
```

### 方法 3: 转换为可访问的 URL

如果需要转换为可访问的 URL，需要：

1. **上传到 OSS/云存储**:
   ```python
   import oss2
   
   # 上传图片到 OSS
   bucket.put_object('images/image.png', image_bytes)
   url = f"https://{bucket_name}.{endpoint}/images/image.png"
   ```

2. **保存到本地并提供 HTTP 服务**:
   ```python
   # 保存到本地
   with open('images/image.png', 'wb') as f:
       f.write(image_bytes)
   
   # 通过 Web 服务器提供访问
   # URL: http://your-server/images/image.png
   ```

## 注意事项

1. **不是 Base64 编码**: `image` 字段存储的是原始的二进制数据，不是 base64 编码的字符串
2. **不是 URL**: `image` 字段不是图片的 URL 链接，而是图片的二进制数据本身
3. **PNG 格式**: 根据文件头判断，图片格式为 PNG
4. **数据完整性**: 图片数据是完整的，可以直接保存为文件使用

## 示例

已提供的脚本：
- `extract_images.py`: 从 parquet 文件提取所有图片并保存为 PNG 文件
- `inspect_image_field.py`: 检查 image 字段的格式和内容

## 测试结果

- ✅ 成功提取并保存测试图片: `test_image.png`
- ✅ 图片格式: PNG
- ✅ 图片尺寸: 1146 x 1320
- ✅ 文件大小: 565KB

