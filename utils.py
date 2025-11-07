"""
工具函数模块
"""

import os
import sys
import logging
import hashlib
from datetime import datetime


def setup_logger(log_file='transfer.log', log_level='INFO'):
    """设置日志系统"""
    logger = logging.getLogger('HF2OSS')
    logger.setLevel(getattr(logging, log_level))
    
    # 文件处理器
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    
    # 控制台处理器
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(getattr(logging, log_level))
    
    # 格式化
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    return logger


def format_bytes(bytes_num):
    """格式化字节数为可读格式"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.2f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.2f} PB"


def format_time(seconds):
    """格式化秒数为可读格式"""
    if seconds < 60:
        return f"{seconds:.1f}秒"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}分钟"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}小时"


def calculate_md5(data):
    """计算数据的 MD5"""
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.md5(data).hexdigest()


def ensure_dir(path):
    """确保目录存在"""
    if not os.path.exists(path):
        os.makedirs(path)


def parse_hf_url(url):
    """
    解析 Hugging Face URL
    
    示例：
    - https://huggingface.co/datasets/PrismaX/SFE/tree/main/images
      -> repo: PrismaX/SFE, type: folder, path: images
    - https://huggingface.co/datasets/AI4Math/MathVista
      -> repo: AI4Math/MathVista, type: repo, path: None
    """
    # 移除协议和域名
    for mirror in ['https://huggingface.co/', 'https://hf-mirror.com/', 'http://huggingface.co/', 'http://hf-mirror.com/']:
        if url.startswith(mirror):
            url = url[len(mirror):]
            break
    
    # 移除 datasets/ 前缀
    if url.startswith('datasets/'):
        url = url[9:]
    
    # 移除尾部斜杠
    url = url.rstrip('/')
    
    # 解析路径
    parts = url.split('/')
    
    if len(parts) >= 2:
        repo = f"{parts[0]}/{parts[1]}"
        
        # 检查是否有子路径
        if len(parts) > 2 and parts[2] == 'tree':
            # tree/main/images 格式
            branch = parts[3] if len(parts) > 3 else 'main'
            if len(parts) > 4:
                path = '/'.join(parts[4:])
                return {
                    'repo': repo,
                    'type': 'folder',
                    'path': path,
                    'branch': branch
                }
            else:
                # 只有 tree/main 但没有具体路径
                return {
                    'repo': repo,
                    'type': 'repo',
                    'path': None,
                    'branch': branch
                }
        
        # 整个仓库
        return {
            'repo': repo,
            'type': 'repo',
            'path': None,
            'branch': 'main'
        }
    
    raise ValueError(f"无法解析 URL: {url}")


class ProgressTracker:
    """进度跟踪器"""
    
    def __init__(self, total_files=0, total_bytes=0):
        self.total_files = total_files
        self.total_bytes = total_bytes
        self.completed_files = 0
        self.completed_bytes = 0
        self.failed_files = 0
        self.start_time = datetime.now()
        self.current_file = None
    
    def start_file(self, filename, size=0):
        """开始处理一个文件"""
        self.current_file = filename
        self.current_file_size = size
        self.current_file_start = datetime.now()
    
    def complete_file(self, size=0):
        """完成一个文件"""
        self.completed_files += 1
        self.completed_bytes += size
        self.current_file = None
    
    def fail_file(self):
        """文件失败"""
        self.failed_files += 1
        self.current_file = None
    
    def get_progress(self):
        """获取进度信息"""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        if self.total_files > 0:
            file_progress = (self.completed_files / self.total_files) * 100
        else:
            file_progress = 0
        
        if self.total_bytes > 0:
            byte_progress = (self.completed_bytes / self.total_bytes) * 100
        else:
            byte_progress = 0
        
        if elapsed > 0 and self.completed_bytes > 0:
            speed = self.completed_bytes / elapsed
        else:
            speed = 0
        
        return {
            'files': f"{self.completed_files}/{self.total_files}",
            'bytes': f"{format_bytes(self.completed_bytes)}/{format_bytes(self.total_bytes)}",
            'file_progress': f"{file_progress:.1f}%",
            'byte_progress': f"{byte_progress:.1f}%",
            'speed': format_bytes(speed) + '/s',
            'elapsed': format_time(elapsed),
            'failed': self.failed_files,
            'current': self.current_file or 'N/A'
        }
    
    def print_progress(self):
        """打印进度"""
        progress = self.get_progress()
        print(f"\r进度: {progress['files']} 文件 | "
              f"{progress['bytes']} | "
              f"{progress['speed']} | "
              f"耗时: {progress['elapsed']} | "
              f"失败: {progress['failed']}", end='', flush=True)


if __name__ == '__main__':
    # 测试解析 URL
    test_urls = [
        'https://huggingface.co/datasets/PrismaX/SFE/tree/main/images',
        'https://huggingface.co/datasets/AI4Math/MathVista',
        'https://hf-mirror.com/datasets/mnist/tree/main/data',
    ]
    
    for url in test_urls:
        print(f"\nURL: {url}")
        result = parse_hf_url(url)
        print(f"  仓库: {result['repo']}")
        print(f"  类型: {result['type']}")
        print(f"  路径: {result['path']}")
        print(f"  分支: {result['branch']}")

