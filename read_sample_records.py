"""
从OSS Bucket指定目录读取parquet文件的前10条记录并保存
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

import oss2
import pandas as pd
import pyarrow.parquet as pq

from config import OSS_CONFIG, TARGET_DIRECTORIES

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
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
    logger.info(f"已连接OSS Bucket: {OSS_CONFIG['bucket_name']}")
    return bucket


def list_parquet_files(bucket, prefix: str) -> List[str]:
    """列举指定目录下的所有parquet文件"""
    parquet_files = []
    logger.info(f"扫描目录: {prefix}")
    
    for obj in oss2.ObjectIteratorV2(bucket, prefix=prefix):
        if obj.key.endswith('.parquet'):
            parquet_files.append(obj.key)
            logger.info(f"发现文件: {obj.key} (大小: {obj.size / 1024 / 1024:.2f} MB)")
    
    logger.info(f"共发现 {len(parquet_files)} 个parquet文件")
    return parquet_files


def download_parquet(bucket, oss_key: str, temp_dir: Path) -> Path:
    """从OSS下载parquet文件到本地"""
    local_file = temp_dir / Path(oss_key).name
    logger.info(f"下载文件: {oss_key}")
    bucket.get_object_to_file(oss_key, str(local_file))
    logger.info(f"下载完成: {local_file}")
    return local_file


def read_first_10_records(parquet_file: Path) -> List[Dict[str, Any]]:
    """读取parquet文件的前10条记录"""
    logger.info(f"读取文件: {parquet_file}")
    
    # 使用pyarrow读取
    parquet_file_obj = pq.ParquetFile(parquet_file)
    
    # 获取schema信息
    schema = parquet_file_obj.schema
    logger.info(f"Schema列数: {len(schema)}")
    logger.info(f"Schema列名: {[field.name for field in schema]}")
    
    # 读取前10条记录
    table = parquet_file_obj.read_row_groups([0], use_threads=False)
    df = table.to_pandas()
    
    # 只取前10条
    df_sample = df.head(10)
    
    logger.info(f"读取到 {len(df_sample)} 条记录")
    logger.info(f"列名: {df_sample.columns.tolist()}")
    
    # 转换为字典列表
    records = []
    for idx, row in df_sample.iterrows():
        record = {}
        for col in df_sample.columns:
            value = row[col]
            # 处理特殊类型
            if isinstance(value, bytes):
                record[col] = f"<bytes: {len(value)} bytes>"
            elif isinstance(value, (list, dict)):
                record[col] = str(value)[:200]  # 限制长度
            else:
                record[col] = value
        records.append(record)
    
    return records


def save_records(records: List[Dict[str, Any]], output_file: Path):
    """保存记录到文件"""
    logger.info(f"保存记录到: {output_file}")
    
    # 保存为JSON格式
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2, default=str)
    
    logger.info(f"已保存 {len(records)} 条记录到 {output_file}")


def main():
    """主函数"""
    # 创建临时目录
    temp_dir = Path('/tmp/parquet_sample')
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # 1. 连接OSS
        bucket = connect_oss()
        
        # 2. 获取第一个目标目录
        if not TARGET_DIRECTORIES:
            logger.error("配置中没有指定目标目录")
            return
        
        target_dir = TARGET_DIRECTORIES[0]
        logger.info(f"使用目标目录: {target_dir}")
        
        # 3. 列出parquet文件
        parquet_files = list_parquet_files(bucket, target_dir)
        
        if not parquet_files:
            logger.error(f"目录 {target_dir} 中没有找到parquet文件")
            return
        
        # 4. 选择第一个文件
        selected_file = parquet_files[0]
        logger.info(f"选择文件: {selected_file}")
        
        # 5. 下载文件
        local_file = download_parquet(bucket, selected_file, temp_dir)
        
        # 6. 读取前10条记录
        records = read_first_10_records(local_file)
        
        # 7. 保存记录
        output_file = Path('sample_records.json')
        save_records(records, output_file)
        
        logger.info("任务完成！")
        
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

