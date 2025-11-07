"""
配置文件 - Hugging Face 数据集传输到阿里云 OSS
"""

# 阿里云 OSS 配置
OSS_CONFIG = {
    'access_key_id': 'YOUR_ACCESS_KEY_ID',
    'access_key_secret': 'YOUR_ACCESS_KEY_SECRET',
    'bucket_name': 'YOUR_BUCKET_NAME',
    'endpoint': 'oss-cn-shanghai.aliyuncs.com',  # 根据你的区域修改
}

# Hugging Face 镜像配置（中国大陆加速）
HF_MIRRORS = {
    'hf-mirror': 'https://hf-mirror.com',  # 国内主流镜像
    'official': 'https://huggingface.co',   # 官方（较慢）
}

# 默认使用的镜像
DEFAULT_MIRROR = 'hf-mirror'

# 数据集列表配置
DATASETS = [
    {
        'name': 'PrismaX/SFE',
        'type': 'folder',  # 下载特定文件夹
        'path': 'images',  # 文件夹路径
        'oss_prefix': 'huggingface/PrismaX_SFE_images',  # OSS 存储路径
    },
    {
        'name': 'AI4Math/MathVista',
        'type': 'repo',  # 下载整个仓库
        'path': None,
        'oss_prefix': 'huggingface/AI4Math_MathVista',
    },
    # 添加更多数据集...
]

# 流式传输配置
STREAM_CONFIG = {
    'chunk_size': 8192,  # 8KB 每次读取
    'buffer_size': 10 * 1024 * 1024,  # 10MB 缓冲区
    'max_workers': 3,  # 并发上传数量
    'retry_times': 3,  # 失败重试次数
}

# 日志配置
LOG_FILE = 'transfer.log'
LOG_LEVEL = 'INFO'
