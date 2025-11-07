"""
阿里云 OSS 上传器模块
支持流式上传，避免占用磁盘空间
"""

import oss2
from typing import Generator
import config
from utils import setup_logger, format_bytes

logger = setup_logger()


class OSSUploader:
    """阿里云 OSS 上传器"""
    
    def __init__(self):
        """初始化上传器"""
        self.auth = oss2.Auth(
            config.OSS_CONFIG['access_key_id'],
            config.OSS_CONFIG['access_key_secret']
        )
        self.bucket = oss2.Bucket(
            self.auth,
            config.OSS_CONFIG['endpoint'],
            config.OSS_CONFIG['bucket_name']
        )
        
        logger.info(f"初始化 OSS 上传器: {config.OSS_CONFIG['bucket_name']}")
    
    def test_connection(self) -> bool:
        """测试 OSS 连接"""
        try:
            # 尝试列出 bucket 信息
            bucket_info = self.bucket.get_bucket_info()
            logger.info(f"OSS 连接成功: {bucket_info.name}")
            return True
        except Exception as e:
            logger.error(f"OSS 连接失败: {e}")
            return False
    
    def file_exists(self, oss_path: str) -> bool:
        """检查文件是否已存在"""
        try:
            return self.bucket.object_exists(oss_path)
        except:
            return False
    
    def get_file_size(self, oss_path: str) -> int:
        """获取 OSS 上已存在文件的大小"""
        try:
            meta = self.bucket.head_object(oss_path)
            return meta.content_length
        except:
            return 0
    
    def upload_stream(self, oss_path: str, data_stream: Generator[bytes, None, None], 
                     total_size: int = 0) -> bool:
        """
        流式上传数据到 OSS
        
        Args:
            oss_path: OSS 对象路径
            data_stream: 数据流生成器
            total_size: 总大小（可选，用于进度显示）
            
        Returns:
            上传是否成功
        """
        logger.debug(f"开始上传: {oss_path} ({format_bytes(total_size)})")
        
        try:
            # 对于大文件，使用分片上传
            if total_size > 10 * 1024 * 1024:  # 10MB 以上使用分片上传
                return self._upload_multipart(oss_path, data_stream, total_size)
            else:
                return self._upload_simple(oss_path, data_stream)
                
        except Exception as e:
            logger.error(f"上传失败: {oss_path}, {e}")
            return False
    
    def _upload_simple(self, oss_path: str, data_stream: Generator[bytes, None, None]) -> bool:
        """简单上传（适合小文件）"""
        try:
            # 收集所有数据
            data = b''.join(data_stream)
            
            # 上传
            result = self.bucket.put_object(oss_path, data)
            
            if result.status == 200:
                logger.debug(f"上传成功: {oss_path}")
                return True
            else:
                logger.error(f"上传失败: {oss_path}, HTTP {result.status}")
                return False
                
        except Exception as e:
            logger.error(f"简单上传失败: {oss_path}, {e}")
            return False
    
    def _upload_multipart(self, oss_path: str, data_stream: Generator[bytes, None, None], 
                         total_size: int) -> bool:
        """分片上传（适合大文件）"""
        try:
            # 初始化分片上传
            upload_id = self.bucket.init_multipart_upload(oss_path).upload_id
            logger.debug(f"初始化分片上传: {oss_path}, upload_id={upload_id}")
            
            parts = []
            part_num = 1
            buffer = b''
            part_size = 10 * 1024 * 1024  # 10MB per part
            
            # 逐块读取并上传
            for chunk in data_stream:
                buffer += chunk
                
                # 当缓冲区达到分片大小时上传
                while len(buffer) >= part_size:
                    part_data = buffer[:part_size]
                    buffer = buffer[part_size:]
                    
                    result = self.bucket.upload_part(
                        oss_path, 
                        upload_id, 
                        part_num, 
                        part_data
                    )
                    parts.append(oss2.models.PartInfo(part_num, result.etag))
                    
                    logger.debug(f"上传分片 {part_num}: {format_bytes(len(part_data))}")
                    part_num += 1
            
            # 上传剩余数据
            if buffer:
                result = self.bucket.upload_part(
                    oss_path, 
                    upload_id, 
                    part_num, 
                    buffer
                )
                parts.append(oss2.models.PartInfo(part_num, result.etag))
                logger.debug(f"上传最后分片 {part_num}: {format_bytes(len(buffer))}")
            
            # 完成分片上传
            result = self.bucket.complete_multipart_upload(oss_path, upload_id, parts)
            
            if result.status == 200:
                logger.debug(f"分片上传成功: {oss_path}, {part_num} 个分片")
                return True
            else:
                logger.error(f"完成分片上传失败: {oss_path}, HTTP {result.status}")
                self.bucket.abort_multipart_upload(oss_path, upload_id)
                return False
                
        except Exception as e:
            logger.error(f"分片上传失败: {oss_path}, {e}")
            try:
                self.bucket.abort_multipart_upload(oss_path, upload_id)
            except:
                pass
            return False
    
    def delete_file(self, oss_path: str) -> bool:
        """删除 OSS 上的文件"""
        try:
            self.bucket.delete_object(oss_path)
            logger.debug(f"删除文件: {oss_path}")
            return True
        except Exception as e:
            logger.error(f"删除文件失败: {oss_path}, {e}")
            return False
    
    def list_files(self, prefix: str = '', max_keys: int = 100) -> list:
        """列出 OSS 上的文件"""
        try:
            files = []
            for obj in oss2.ObjectIterator(self.bucket, prefix=prefix, max_keys=max_keys):
                files.append({
                    'key': obj.key,
                    'size': obj.size,
                    'last_modified': obj.last_modified
                })
            return files
        except Exception as e:
            logger.error(f"列出文件失败: {e}")
            return []


def test_uploader():
    """测试上传器"""
    uploader = OSSUploader()
    
    print("\n" + "="*60)
    print("测试 OSS 上传器")
    print("="*60)
    
    # 测试连接
    if uploader.test_connection():
        print("✓ 连接成功")
    else:
        print("✗ 连接失败")
        return
    
    # 测试上传小文件
    test_data = b"Hello, OSS!" * 1000
    test_path = 'test/upload_test.txt'
    
    def data_generator():
        yield test_data
    
    if uploader.upload_stream(test_path, data_generator(), len(test_data)):
        print(f"✓ 上传测试文件成功: {test_path}")
        
        # 检查文件是否存在
        if uploader.file_exists(test_path):
            print(f"✓ 文件存在验证成功")
            
            # 获取文件大小
            size = uploader.get_file_size(test_path)
            print(f"✓ 文件大小: {format_bytes(size)}")
            
            # 删除测试文件
            if uploader.delete_file(test_path):
                print(f"✓ 测试文件已清理")
    else:
        print(f"✗ 上传测试文件失败")


if __name__ == '__main__':
    test_uploader()

