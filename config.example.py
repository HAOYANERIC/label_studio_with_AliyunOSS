"""
配置文件示例 - Parquet图片解包工具

使用方法：
1. 复制此文件为 config.py
2. 填入你的阿里云 OSS 配置信息
3. 配置目标目录列表
"""

# 阿里云 OSS 配置
OSS_CONFIG = {
    'access_key_id': 'YOUR_ACCESS_KEY_ID',  # 替换为你的 AccessKey ID
    'access_key_secret': 'YOUR_ACCESS_KEY_SECRET',  # 替换为你的 AccessKey Secret
    'bucket_name': 'YOUR_BUCKET_NAME',  # 替换为你的 Bucket 名称
    'endpoint': 'oss-cn-shanghai.aliyuncs.com',  # 替换为你的 Endpoint（如：oss-cn-beijing.aliyuncs.com）
}

# 处理配置
PROCESS_CONFIG = {
    'max_file_size': 4 * 1024 * 1024 * 1024,  # 4GB 限制
    'temp_dir': '/tmp/parquet_processing',  # 临时目录
    'image_quality': 95,  # JPG 质量（1-100）
    'timeout': 30,  # 下载超时时间（秒）
    'retry_times': 3,  # 重试次数
    'batch_size': 20,  # 每批处理的记录数（降低可减少内存使用）
}

# 目标目录列表（可批量处理）
TARGET_DIRECTORIES = [
    # 示例：
    # 'huggingface/dataset1/data/',
    # 'huggingface/dataset2/data/',
    # 添加更多目录...
]

# 日志配置
LOG_FILE = 'parquet_processor.log'
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR

