#!/usr/bin/env python3
"""
从 parquet 文件中提取图片并保存为 PNG 文件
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


def extract_images_from_parquet(parquet_file: Path, output_dir: Path, max_records: int = None):
    """
    从 parquet 文件中提取图片
    
    Args:
        parquet_file: parquet 文件路径
        output_dir: 输出目录
        max_records: 最大提取记录数（None 表示全部）
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"读取 parquet 文件: {parquet_file}")
    
    # 使用 pyarrow 读取（分批读取以节省内存）
    parquet_file_obj = pq.ParquetFile(parquet_file)
    
    # 获取总行数
    num_row_groups = parquet_file_obj.num_row_groups
    logger.info(f"文件包含 {num_row_groups} 个 row groups")
    
    # 只读取第一个 row group（前10条记录通常在一个 row group 中）
    table = parquet_file_obj.read_row_groups([0], use_threads=False)
    df = table.to_pandas()
    
    if max_records:
        df = df.head(max_records)
    
    logger.info(f"找到 {len(df)} 条记录")
    
    if 'image' not in df.columns:
        logger.error("没有找到 'image' 列")
        return
    
    success_count = 0
    error_count = 0
    
    for idx, row in df.iterrows():
        image_data = row.get('image')
        question_id = row.get('question_id', f'record_{idx}')
        
        if image_data is None:
            logger.warning(f"[{idx+1}/{len(df)}] {question_id}: 跳过（无 image 数据）")
            continue
        
        try:
            # 检查 image_data 的类型
            if isinstance(image_data, dict):
                # 如果是 dict，提取 bytes
                if 'bytes' in image_data:
                    image_bytes = image_data['bytes']
                else:
                    logger.warning(f"[{idx+1}/{len(df)}] {question_id}: dict 中没有 'bytes' 键")
                    error_count += 1
                    continue
            elif isinstance(image_data, bytes):
                # 如果直接是 bytes
                image_bytes = image_data
            else:
                logger.warning(f"[{idx+1}/{len(df)}] {question_id}: 不支持的 image 类型: {type(image_data)}")
                error_count += 1
                continue
            
            # 检查是否是 PNG 图片
            if not isinstance(image_bytes, bytes):
                logger.warning(f"[{idx+1}/{len(df)}] {question_id}: bytes 数据不是 bytes 类型")
                error_count += 1
                continue
            
            # 检查 PNG 文件头
            if image_bytes[:4] != b'\x89PNG':
                logger.warning(f"[{idx+1}/{len(df)}] {question_id}: 不是 PNG 格式（前4字节: {image_bytes[:4]}）")
                # 仍然尝试保存，可能是其他格式
                ext = '.bin'
            else:
                ext = '.png'
            
            # 保存图片
            output_file = output_dir / f"{question_id}{ext}"
            with open(output_file, 'wb') as f:
                f.write(image_bytes)
            
            file_size = len(image_bytes)
            logger.info(f"[{idx+1}/{len(df)}] {question_id}: ✓ 已保存 ({file_size} bytes)")
            success_count += 1
            
        except Exception as e:
            logger.error(f"[{idx+1}/{len(df)}] {question_id}: ✗ 错误: {e}")
            error_count += 1
    
    logger.info(f"\n完成！成功: {success_count}, 失败: {error_count}, 总计: {len(df)}")


def main():
    """主函数"""
    temp_dir = Path('/tmp/parquet_extract')
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    # 输出目录
    output_dir = Path(__file__).parent / 'extracted_images'
    
    try:
        # 连接 OSS
        bucket = connect_oss()
        
        # 获取第一个目标目录
        if not TARGET_DIRECTORIES:
            logger.error("配置中没有指定目标目录")
            return
        
        target_dir = TARGET_DIRECTORIES[0]
        logger.info(f"使用目标目录: {target_dir}")
        
        # 列出 parquet 文件
        parquet_files = []
        for obj in oss2.ObjectIteratorV2(bucket, prefix=target_dir):
            if obj.key.endswith('.parquet'):
                parquet_files.append(obj.key)
                logger.info(f"发现文件: {obj.key} (大小: {obj.size / 1024 / 1024:.2f} MB)")
        
        if not parquet_files:
            logger.error(f"目录 {target_dir} 中没有找到 parquet 文件")
            return
        
        # 选择第一个文件
        selected_file = parquet_files[0]
        logger.info(f"选择文件: {selected_file}")
        
        # 下载文件
        local_file = temp_dir / Path(selected_file).name
        logger.info(f"下载文件: {selected_file}")
        bucket.get_object_to_file(selected_file, str(local_file))
        logger.info(f"下载完成: {local_file}")
        
        # 提取图片（只提取前10条作为示例）
        extract_images_from_parquet(local_file, output_dir, max_records=10)
        
        logger.info(f"\n图片已保存到: {output_dir}")
        
    except Exception as e:
        logger.error(f"发生错误: {e}", exc_info=True)
    finally:
        # 清理临时文件
        if temp_dir.exists():
            for file in temp_dir.glob('*.parquet'):
                try:
                    file.unlink()
                    logger.info(f"清理临时文件: {file}")
                except:
                    pass


if __name__ == '__main__':
    main()

