#!/usr/bin/env python3
"""
直接检查 parquet 文件中 image 字段的真实格式
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any

import oss2
import pandas as pd
import pyarrow.parquet as pq

from config import OSS_CONFIG, TARGET_DIRECTORIES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def connect_oss():
    """连接OSS"""
    auth = oss2.Auth(
        OSS_CONFIG['access_key_id'],
        OSS_CONFIG['access_key_secret']
    )
    bucket = oss2.Bucket(
        auth,
        OSS_CONFIG['endpoint'],
        OSS_CONFIG['bucket_name']
    )
    return bucket


def inspect_image_field():
    """检查 image 字段的真实格式"""
    temp_dir = Path('/tmp/parquet_inspect')
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        bucket = connect_oss()
        target_dir = TARGET_DIRECTORIES[0]
        
        # 列出文件
        parquet_files = []
        for obj in oss2.ObjectIteratorV2(bucket, prefix=target_dir):
            if obj.key.endswith('.parquet'):
                parquet_files.append(obj.key)
                break  # 只取第一个
        
        if not parquet_files:
            logger.error("没有找到 parquet 文件")
            return
        
        # 下载文件
        oss_key = parquet_files[0]
        local_file = temp_dir / Path(oss_key).name
        logger.info(f"下载文件: {oss_key}")
        bucket.get_object_to_file(oss_key, str(local_file))
        
        # 读取第一条记录
        parquet_file_obj = pq.ParquetFile(local_file)
        table = parquet_file_obj.read_row_groups([0], use_threads=False)
        df = table.to_pandas()
        
        if len(df) == 0:
            logger.error("文件为空")
            return
        
        # 获取第一条记录
        first_row = df.iloc[0]
        logger.info(f"列名: {df.columns.tolist()}")
        
        # 检查 image 字段
        if 'image' in df.columns:
            image_value = first_row['image']
            logger.info(f"\n{'='*80}")
            logger.info(f"Image 字段分析:")
            logger.info(f"{'='*80}")
            logger.info(f"类型: {type(image_value)}")
            logger.info(f"值: {image_value}")
            
            # 如果是 bytes
            if isinstance(image_value, bytes):
                logger.info(f"✓ 这是 bytes 类型")
                logger.info(f"长度: {len(image_value)} bytes")
                logger.info(f"前16字节（hex）: {image_value[:16].hex()}")
                logger.info(f"前16字节（repr）: {repr(image_value[:16])}")
                
                # 检查是否是 PNG
                if image_value[:4] == b'\x89PNG':
                    logger.info(f"✓ 这是 PNG 图片")
                    # 保存为文件测试
                    test_file = Path('test_image.png')
                    with open(test_file, 'wb') as f:
                        f.write(image_value)
                    logger.info(f"✓ 已保存测试图片: {test_file}")
            
            # 如果是 dict
            elif isinstance(image_value, dict):
                logger.info(f"✓ 这是 dict 类型")
                logger.info(f"键: {image_value.keys()}")
                if 'bytes' in image_value:
                    bytes_data = image_value['bytes']
                    logger.info(f"  'bytes' 类型: {type(bytes_data)}")
                    if isinstance(bytes_data, bytes):
                        logger.info(f"  'bytes' 长度: {len(bytes_data)} bytes")
                        if bytes_data[:4] == b'\x89PNG':
                            logger.info(f"  ✓ 这是 PNG 图片")
                            test_file = Path('test_image.png')
                            with open(test_file, 'wb') as f:
                                f.write(bytes_data)
                            logger.info(f"  ✓ 已保存测试图片: {test_file}")
            
            # 如果是字符串
            elif isinstance(image_value, str):
                logger.info(f"✓ 这是 str 类型")
                logger.info(f"长度: {len(image_value)} 字符")
                logger.info(f"前200字符: {image_value[:200]}")
                
                # 尝试解析
                try:
                    import ast
                    parsed = ast.literal_eval(image_value)
                    logger.info(f"✓ 可以解析为: {type(parsed)}")
                    if isinstance(parsed, dict) and 'bytes' in parsed:
                        bytes_data = parsed['bytes']
                        if isinstance(bytes_data, bytes):
                            logger.info(f"  ✓ 提取到 bytes，长度: {len(bytes_data)}")
                            if bytes_data[:4] == b'\x89PNG':
                                test_file = Path('test_image.png')
                                with open(test_file, 'wb') as f:
                                    f.write(bytes_data)
                                logger.info(f"  ✓ 已保存测试图片: {test_file}")
                except:
                    logger.info(f"✗ 无法解析为 Python 对象")
            
            # 如果是其他类型
            else:
                logger.info(f"✗ 未知类型: {type(image_value)}")
        else:
            logger.error("没有找到 'image' 列")
            logger.info(f"可用列: {df.columns.tolist()}")
    
    except Exception as e:
        logger.error(f"错误: {e}", exc_info=True)
    finally:
        # 清理
        if temp_dir.exists():
            for file in temp_dir.glob('*.parquet'):
                try:
                    file.unlink()
                except:
                    pass


if __name__ == '__main__':
    inspect_image_field()

