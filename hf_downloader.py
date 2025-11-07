"""
Hugging Face 下载器模块
支持两种模式：
1. 下载整个仓库
2. 下载仓库中的特定文件夹
"""

import os
import requests
from typing import List, Dict, Generator
import config
from utils import setup_logger, format_bytes

logger = setup_logger()


class HFDownloader:
    """Hugging Face 下载器"""
    
    def __init__(self, mirror='hf-mirror'):
        """
        初始化下载器
        
        Args:
            mirror: 使用的镜像站点 ('hf-mirror' 或 'official')
        """
        self.base_url = config.HF_MIRRORS.get(mirror, config.HF_MIRRORS['hf-mirror'])
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'HF2OSS/1.0'
        })
        logger.info(f"初始化 HF 下载器，使用镜像: {self.base_url}")
    
    def list_repo_files(self, repo_name: str, path: str = None, branch: str = 'main') -> List[Dict]:
        """
        列出仓库中的文件
        
        Args:
            repo_name: 仓库名称，如 'AI4Math/MathVista'
            path: 子路径，如 'images'（None 表示根目录）
            branch: 分支名称
            
        Returns:
            文件列表，每个文件包含 path, size, type 等信息
        """
        logger.info(f"列出仓库文件: {repo_name}, 路径: {path or '根目录'}")
        
        files = []
        
        # 使用 API 递归列出所有文件
        def list_recursive(current_path=''):
            api_path = f"{current_path}" if current_path else ''
            api_url = f"{self.base_url}/api/datasets/{repo_name}/tree/{branch}/{api_path}"
            
            try:
                response = self.session.get(api_url, timeout=30)
                
                if response.status_code == 200:
                    items = response.json()
                    
                    for item in items:
                        item_path = item.get('path', '')
                        item_type = item.get('type', '')
                        
                        # 如果指定了 path，只处理该路径下的文件
                        if path and not item_path.startswith(path + '/') and item_path != path:
                            continue
                        
                        if item_type == 'file':
                            files.append({
                                'path': item_path,
                                'size': item.get('size', 0),
                                'type': 'file',
                                'oid': item.get('oid', ''),
                            })
                            logger.debug(f"  发现文件: {item_path} ({format_bytes(item.get('size', 0))})")
                        
                        elif item_type == 'directory':
                            # 递归列出子目录
                            list_recursive(item_path)
                
                elif response.status_code == 404:
                    logger.warning(f"路径不存在: {api_path}")
                else:
                    logger.error(f"API 请求失败: {response.status_code}")
                    
            except Exception as e:
                logger.error(f"列出文件失败: {e}")
        
        # 开始递归列出
        if path:
            # 先检查路径是否存在
            check_url = f"{self.base_url}/api/datasets/{repo_name}/tree/{branch}/{path}"
            try:
                response = self.session.get(check_url, timeout=30)
                if response.status_code == 200:
                    items = response.json()
                    for item in items:
                        item_path = item.get('path', '')
                        item_type = item.get('type', '')
                        
                        if item_type == 'file':
                            files.append({
                                'path': item_path,
                                'size': item.get('size', 0),
                                'type': 'file',
                                'oid': item.get('oid', ''),
                            })
                        elif item_type == 'directory':
                            list_recursive(item_path)
                else:
                    logger.error(f"路径不存在或无法访问: {path}")
            except Exception as e:
                logger.error(f"检查路径失败: {e}")
        else:
            list_recursive('')
        
        logger.info(f"共发现 {len(files)} 个文件，总大小: {format_bytes(sum(f['size'] for f in files))}")
        return files
    
    def download_file_stream(self, repo_name: str, file_path: str, branch: str = 'main') -> Generator[bytes, None, None]:
        """
        流式下载文件
        
        Args:
            repo_name: 仓库名称
            file_path: 文件路径
            branch: 分支名称
            
        Yields:
            文件内容的字节块
        """
        download_url = f"{self.base_url}/datasets/{repo_name}/resolve/{branch}/{file_path}"
        
        logger.debug(f"开始下载: {file_path}")
        
        try:
            response = self.session.get(download_url, stream=True, timeout=60)
            
            if response.status_code == 200:
                for chunk in response.iter_content(chunk_size=config.STREAM_CONFIG['chunk_size']):
                    if chunk:
                        yield chunk
            else:
                logger.error(f"下载失败: {file_path}, HTTP {response.status_code}")
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            logger.error(f"下载异常: {file_path}, {e}")
            raise
    
    def get_file_info(self, repo_name: str, file_path: str, branch: str = 'main') -> Dict:
        """
        获取文件信息（不下载）
        
        Returns:
            包含 size, type, url 等信息的字典
        """
        download_url = f"{self.base_url}/datasets/{repo_name}/resolve/{branch}/{file_path}"
        
        try:
            response = self.session.head(download_url, timeout=30)
            
            if response.status_code == 200:
                return {
                    'path': file_path,
                    'size': int(response.headers.get('Content-Length', 0)),
                    'content_type': response.headers.get('Content-Type', ''),
                    'url': download_url
                }
            else:
                logger.warning(f"获取文件信息失败: {file_path}, HTTP {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"获取文件信息异常: {file_path}, {e}")
            return None


def test_list_files():
    """测试列出文件功能"""
    downloader = HFDownloader()
    
    print("\n" + "="*60)
    print("测试 1: 列出整个仓库")
    print("="*60)
    files = downloader.list_repo_files('mnist')
    print(f"文件数量: {len(files)}")
    for f in files[:5]:  # 只显示前5个
        print(f"  {f['path']}: {format_bytes(f['size'])}")
    
    print("\n" + "="*60)
    print("测试 2: 列出特定文件夹")
    print("="*60)
    # 注意：这里使用一个已知有子目录的仓库测试
    files = downloader.list_repo_files('mnist', path='data')
    print(f"文件数量: {len(files)}")
    for f in files[:5]:
        print(f"  {f['path']}: {format_bytes(f['size'])}")


if __name__ == '__main__':
    test_list_files()

