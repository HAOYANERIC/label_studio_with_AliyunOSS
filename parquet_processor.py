"""
Parquet图片解包工具 - 主程序
从阿里云OSS下载parquet文件，解包其中的图片并上传回OSS
"""

import os
import sys
import logging
import base64
import io
import re
import tempfile
from pathlib import Path
from typing import Optional, Tuple, List
from urllib.parse import urlparse

import oss2
import pandas as pd
import pyarrow.parquet as pq
import requests
from PIL import Image

from config import OSS_CONFIG, PROCESS_CONFIG, TARGET_DIRECTORIES


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('parquet_processor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class ParquetImageProcessor:
    """Parquet文件图片处理器"""
    
    def __init__(self):
        """初始化OSS连接"""
        auth = oss2.Auth(
            OSS_CONFIG['access_key_id'],
            OSS_CONFIG['access_key_secret']
        )
        self.bucket = oss2.Bucket(
            auth,
            OSS_CONFIG['endpoint'],
            OSS_CONFIG['bucket_name']
        )
        
        # 创建临时目录
        self.temp_dir = Path(PROCESS_CONFIG['temp_dir'])
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"初始化完成 - Bucket: {OSS_CONFIG['bucket_name']}")
    
    def list_parquet_files(self, prefix: str) -> List[str]:
        """列举指定目录下的所有parquet文件"""
        parquet_files = []
        
        logger.info(f"开始扫描目录: {prefix}")
        
        for obj in oss2.ObjectIteratorV2(self.bucket, prefix=prefix):
            if obj.key.endswith('.parquet'):
                parquet_files.append(obj.key)
                logger.info(f"发现parquet文件: {obj.key} (大小: {obj.size / 1024 / 1024:.2f} MB)")
        
        logger.info(f"共发现 {len(parquet_files)} 个parquet文件")
        return parquet_files
    
    def check_file_size(self, oss_key: str) -> bool:
        """检查文件大小是否在安全范围内"""
        try:
            meta = self.bucket.head_object(oss_key)
            file_size = meta.content_length
            
            max_size = PROCESS_CONFIG['max_file_size']
            if file_size >= max_size:
                logger.warning(
                    f"文件 {oss_key} 超过大小限制 "
                    f"({file_size / 1024 / 1024 / 1024:.2f} GB > {max_size / 1024 / 1024 / 1024:.2f} GB)"
                )
                return False
            
            logger.info(f"文件 {oss_key} 大小检查通过 ({file_size / 1024 / 1024:.2f} MB)")
            return True
        except Exception as e:
            logger.error(f"检查文件大小失败 {oss_key}: {e}")
            return False
    
    def download_parquet(self, oss_key: str) -> Optional[Path]:
        """从OSS下载parquet文件到本地"""
        try:
            local_file = self.temp_dir / Path(oss_key).name
            
            logger.info(f"开始下载: {oss_key}")
            self.bucket.get_object_to_file(oss_key, str(local_file))
            logger.info(f"下载完成: {local_file}")
            
            return local_file
        except Exception as e:
            logger.error(f"下载文件失败 {oss_key}: {e}")
            return None
    
    def is_url(self, text: str) -> bool:
        """判断字符串是否为URL"""
        if not isinstance(text, str):
            return False
        
        # 简单的URL检测
        url_pattern = re.compile(
            r'^https?://',
            re.IGNORECASE
        )
        return bool(url_pattern.match(text))
    
    def is_base64_image(self, text: str) -> bool:
        """判断字符串是否为base64编码的图片"""
        if not isinstance(text, str):
            return False
        
        # 检查是否以data:image开头
        if text.startswith('data:image'):
            return True
        
        # 尝试解码base64
        try:
            # 移除可能的data URI前缀
            if ',' in text:
                text = text.split(',', 1)[1]
            
            # 尝试解码
            decoded = base64.b64decode(text, validate=True)
            
            # 检查是否为有效图片
            if len(decoded) > 100:  # 合理的图片大小
                return True
        except Exception:
            pass
        
        return False
    
    def download_image_from_url(self, url: str) -> Optional[bytes]:
        """从URL下载图片"""
        try:
            response = requests.get(
                url,
                timeout=PROCESS_CONFIG['timeout'],
                stream=True
            )
            response.raise_for_status()
            
            return response.content
        except Exception as e:
            logger.error(f"从URL下载图片失败 {url}: {e}")
            return None
    
    def decode_base64_image(self, base64_str: str) -> Optional[bytes]:
        """解码base64图片并转换为JPG格式"""
        try:
            # 移除data URI前缀
            if ',' in base64_str:
                base64_str = base64_str.split(',', 1)[1]
            
            # 解码base64
            image_data = base64.b64decode(base64_str)
            
            # 用PIL打开并转换为JPG
            image = Image.open(io.BytesIO(image_data))
            
            # 转换为RGB（如果是RGBA或其他格式）
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 保存为JPG格式
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=PROCESS_CONFIG['image_quality'])
            output.seek(0)
            
            return output.read()
        except Exception as e:
            logger.error(f"解码base64图片失败: {e}")
            return None
    
    def upload_image_to_oss(self, image_data: bytes, oss_key: str) -> bool:
        """上传图片到OSS"""
        try:
            self.bucket.put_object(oss_key, image_data)
            logger.info(f"上传成功: {oss_key}")
            return True
        except Exception as e:
            logger.error(f"上传图片失败 {oss_key}: {e}")
            return False
    
    def process_parquet_file(self, oss_key: str) -> bool:
        """处理单个parquet文件"""
        logger.info(f"\n{'='*80}")
        logger.info(f"开始处理文件: {oss_key}")
        logger.info(f"{'='*80}")
        
        # 1. 检查文件大小
        if not self.check_file_size(oss_key):
            logger.warning(f"跳过文件（大小超限）: {oss_key}")
            return False
        
        # 2. 下载文件
        local_file = self.download_parquet(oss_key)
        if not local_file:
            logger.error(f"跳过文件（下载失败）: {oss_key}")
            return False
        
        try:
            # 3. 先获取文件元数据（不加载数据）
            logger.info(f"开始分析parquet文件...")
            parquet_file = pq.ParquetFile(local_file)
            
            # 检查schema中是否有image列或decoded_image列
            schema_names = [field.name for field in parquet_file.schema]
            logger.info(f"Schema 列: {schema_names}")
            
            # 优先使用decoded_image列，其次使用image列
            # 注意：PyArrow schema 中可能显示 'bytes' 和 'path'（struct 类型的字段）
            # 但读取到 pandas 后会合并成一个 'image' 列（dict 格式）
            if 'decoded_image' in schema_names:
                image_column = 'decoded_image'
                logger.info("使用'decoded_image'列")
            elif 'image' in schema_names:
                image_column = 'image'
                logger.info("使用'image'列")
            elif 'bytes' in schema_names and 'path' in schema_names:
                # Schema 中有 bytes 和 path，但读取后会变成 image 列
                # 这是 HuggingFace datasets 的 Image 类型的特征
                image_column = 'image'
                logger.info("检测到 Image 类型（schema中有bytes+path，读取后为image列）")
            else:
                logger.warning(f"文件中没有'image'或'decoded_image'列，可用列: {schema_names}")
                return False
            
            total_rows = parquet_file.metadata.num_rows
            logger.info(f"文件包含 {total_rows} 条记录，将分批处理以节省内存")
            
            # 4. 准备上传目录（在parquet文件所在目录创建同名文件夹）
            parquet_dir = os.path.dirname(oss_key)
            parquet_name = Path(oss_key).stem  # 不含扩展名的文件名
            upload_prefix = f"{parquet_dir}/{parquet_name}/"
            
            logger.info(f"图片将上传到: {upload_prefix}")
            
            # 5. 分批处理每条记录（使用pyarrow的批量迭代器节省内存）
            success_count = 0
            fail_count = 0
            batch_size = PROCESS_CONFIG['batch_size']  # 从配置读取批次大小
            
            row_idx = 0  # 全局行索引
            
            # 只读取 image 列（节省内存）
            columns_to_read = [image_column]
            
            # 使用iter_batches逐批读取数据
            for batch in parquet_file.iter_batches(batch_size=batch_size, columns=columns_to_read):
                # 将Arrow批次转换为pandas DataFrame
                df_batch = batch.to_pandas()
                
                batch_start = row_idx
                batch_end = row_idx + len(df_batch)
                logger.info(f"处理批次 [{batch_start+1}-{batch_end}/{total_rows}]")
                
                # 处理当前批次的每条记录
                for local_idx in range(len(df_batch)):
                    current_row_idx = row_idx + local_idx
                    
                    # 获取 image 数据
                    image_field = df_batch.iloc[local_idx][image_column]
                    
                    try:
                        image_data = None
                        image_extension = 'png'  # 默认为png（根据实际数据）
                        image_filename = f"image_{current_row_idx:06d}"
                        
                        # 判断类型并处理
                        # 根据 extract_images.py 的验证，image字段是dict格式：{'bytes': b'...', 'path': None}
                        if isinstance(image_field, dict) and 'bytes' in image_field:
                            # HuggingFace datasets格式：{'bytes': b'...', 'path': 'xxx.jpg'}
                            image_bytes = image_field['bytes']
                            
                            # 检查bytes是否有效
                            if not isinstance(image_bytes, bytes) or len(image_bytes) == 0:
                                logger.warning(f"[{current_row_idx+1}/{total_rows}] 跳过（无效的bytes数据）")
                                fail_count += 1
                                continue
                            
                            # 从path获取文件名（如果path不为None）
                            if 'path' in image_field and image_field['path'] is not None:
                                original_path = Path(image_field['path'])
                                image_filename = original_path.stem
                            
                            # 检测图片格式（从字节头判断）- 这是最可靠的方式
                            if len(image_bytes) >= 4:
                                if image_bytes[:4] == b'\x89PNG':
                                    image_extension = 'png'
                                    image_data = image_bytes  # PNG直接使用原始数据
                                elif image_bytes[:2] == b'\xff\xd8':
                                    image_extension = 'jpg'
                                    image_data = image_bytes  # JPG直接使用原始数据
                                elif image_bytes[:4] == b'GIF8':
                                    image_extension = 'gif'
                                    image_data = image_bytes  # GIF直接使用原始数据
                                elif image_bytes[:4] == b'RIFF' and len(image_bytes) >= 12 and image_bytes[8:12] == b'WEBP':
                                    image_extension = 'webp'
                                    image_data = image_bytes  # WEBP直接使用原始数据
                                else:
                                    # 未知格式，尝试用PIL打开并转换为PNG
                                    logger.warning(f"[{current_row_idx+1}/{total_rows}] 未知图片格式，尝试转换...")
                                    try:
                                        image = Image.open(io.BytesIO(image_bytes))
                                        if image.mode != 'RGB':
                                            image = image.convert('RGB')
                                        output = io.BytesIO()
                                        image.save(output, format='PNG')
                                        image_data = output.getvalue()
                                        image_extension = 'png'
                                    except Exception as e:
                                        logger.error(f"[{current_row_idx+1}/{total_rows}] 无法识别图片格式: {e}")
                                        fail_count += 1
                                        continue
                            else:
                                logger.warning(f"[{current_row_idx+1}/{total_rows}] 图片数据太小（{len(image_bytes)} bytes）")
                                fail_count += 1
                                continue
                            
                            logger.info(f"[{current_row_idx+1}/{total_rows}] 处理图片: {image_filename}.{image_extension} ({len(image_bytes)} bytes)")
                        
                        elif self.is_url(image_field):
                            # URL格式（保留支持，虽然当前数据集不使用）
                            logger.info(f"[{current_row_idx+1}/{total_rows}] 处理URL图片: {image_field[:100]}...")
                            image_data = self.download_image_from_url(image_field)
                            # 尝试从URL获取扩展名
                            parsed_url = urlparse(image_field)
                            path_ext = Path(parsed_url.path).suffix.lower()
                            if path_ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                                image_extension = path_ext.lstrip('.')
                            
                        elif self.is_base64_image(image_field):
                            # Base64格式（保留支持，虽然当前数据集不使用）
                            logger.info(f"[{current_row_idx+1}/{total_rows}] 处理base64图片...")
                            image_data = self.decode_base64_image(image_field)
                            image_extension = 'jpg'  # base64都转换为jpg
                        
                        elif isinstance(image_field, bytes):
                            # 直接是bytes格式
                            logger.info(f"[{current_row_idx+1}/{total_rows}] 处理bytes格式图片...")
                            image_bytes = image_field
                            if len(image_bytes) >= 4:
                                if image_bytes[:4] == b'\x89PNG':
                                    image_extension = 'png'
                                elif image_bytes[:2] == b'\xff\xd8':
                                    image_extension = 'jpg'
                                elif image_bytes[:4] == b'GIF8':
                                    image_extension = 'gif'
                                elif image_bytes[:4] == b'RIFF' and len(image_bytes) >= 12 and image_bytes[8:12] == b'WEBP':
                                    image_extension = 'webp'
                            image_data = image_bytes
                        
                        else:
                            logger.warning(f"[{current_row_idx+1}/{total_rows}] 无法识别的图片格式: {type(image_field)}, 跳过")
                            fail_count += 1
                            continue
                        
                        # 上传图片
                        if image_data:
                            image_oss_key = f"{upload_prefix}{image_filename}.{image_extension}"
                            if self.upload_image_to_oss(image_data, image_oss_key):
                                success_count += 1
                            else:
                                fail_count += 1
                            
                            # 立即释放图片数据内存
                            del image_data
                            if 'image_bytes' in locals():
                                del image_bytes
                        else:
                            logger.error(f"[{current_row_idx+1}/{total_rows}] 获取图片数据失败")
                            fail_count += 1
                    
                    except Exception as e:
                        logger.error(f"[{current_row_idx+1}/{total_rows}] 处理记录失败: {e}", exc_info=True)
                        fail_count += 1
                    
                    finally:
                        # 确保每条记录处理完后释放内存
                        if 'image_field' in locals():
                            del image_field
                
                # 更新全局行索引
                row_idx = batch_end
                
                # 清理当前批次的内存
                del df_batch
                del batch
                
                # 每处理一批后记录进度
                logger.info(f"批次完成 - 当前成功: {success_count}, 失败: {fail_count}")
            
            logger.info(f"\n处理完成 - 成功: {success_count}, 失败: {fail_count}")
            
            # 6. 删除本地parquet文件（保留OSS文件不删除）
            logger.info(f"删除本地临时文件: {local_file}")
            local_file.unlink()
            logger.info(f"保留OSS原始文件: {oss_key}")
            
            return True
            
        except Exception as e:
            logger.error(f"处理parquet文件失败 {oss_key}: {e}", exc_info=True)
            # 清理本地文件
            if local_file and local_file.exists():
                local_file.unlink()
            return False
    
    def process_directory(self, prefix: str):
        """处理指定目录下的所有parquet文件"""
        logger.info(f"\n\n{'#'*80}")
        logger.info(f"开始处理目录: {prefix}")
        logger.info(f"{'#'*80}\n")
        
        # 列举所有parquet文件
        parquet_files = self.list_parquet_files(prefix)
        
        if not parquet_files:
            logger.warning(f"目录 {prefix} 中没有找到parquet文件")
            return
        
        # 逐个处理
        total = len(parquet_files)
        success = 0
        failed = 0
        
        for i, parquet_file in enumerate(parquet_files, 1):
            logger.info(f"\n进度: [{i}/{total}]")
            
            if self.process_parquet_file(parquet_file):
                success += 1
            else:
                failed += 1
        
        logger.info(f"\n\n{'#'*80}")
        logger.info(f"目录 {prefix} 处理完成")
        logger.info(f"总计: {total} 个文件 | 成功: {success} | 失败: {failed}")
        logger.info(f"{'#'*80}\n\n")
    
    def run(self, directories: List[str] = None):
        """运行处理器，处理多个目录"""
        if directories is None:
            directories = TARGET_DIRECTORIES
        
        logger.info("="*80)
        logger.info("Parquet图片解包工具启动")
        logger.info("="*80)
        logger.info(f"将处理 {len(directories)} 个目录")
        
        for directory in directories:
            try:
                self.process_directory(directory)
            except Exception as e:
                logger.error(f"处理目录 {directory} 时发生错误: {e}", exc_info=True)
        
        logger.info("\n" + "="*80)
        logger.info("所有任务完成！")
        logger.info("="*80)


def main():
    """主函数"""
    processor = ParquetImageProcessor()
    processor.run()


if __name__ == '__main__':
    main()

