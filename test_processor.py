#!/usr/bin/env python3
"""
测试 parquet_processor.py 的图片提取和上传功能
仅处理前10条记录作为测试
"""

import logging
from pathlib import Path
from parquet_processor import ParquetImageProcessor
from config import OSS_CONFIG, PROCESS_CONFIG, TARGET_DIRECTORIES

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_single_file():
    """测试处理单个文件的前几条记录"""
    logger.info("="*80)
    logger.info("开始测试 parquet_processor")
    logger.info("="*80)
    
    # 创建处理器实例
    processor = ParquetImageProcessor()
    
    # 获取第一个目标目录
    if not TARGET_DIRECTORIES:
        logger.error("配置中没有指定目标目录")
        return
    
    target_dir = TARGET_DIRECTORIES[0]
    logger.info(f"目标目录: {target_dir}")
    
    # 列举parquet文件
    parquet_files = processor.list_parquet_files(target_dir)
    
    if not parquet_files:
        logger.error(f"目录 {target_dir} 中没有找到parquet文件")
        return
    
    # 选择第一个文件
    selected_file = parquet_files[0]
    logger.info(f"选择文件: {selected_file}")
    
    # 临时修改批次大小为10（仅处理10条记录作为测试）
    original_batch_size = PROCESS_CONFIG['batch_size']
    PROCESS_CONFIG['batch_size'] = 10
    
    try:
        # 处理文件
        success = processor.process_parquet_file(selected_file)
        
        if success:
            logger.info("\n" + "="*80)
            logger.info("✓ 测试成功！")
            logger.info("="*80)
        else:
            logger.error("\n" + "="*80)
            logger.error("✗ 测试失败！")
            logger.error("="*80)
    
    finally:
        # 恢复原始批次大小
        PROCESS_CONFIG['batch_size'] = original_batch_size


if __name__ == '__main__':
    test_single_file()

