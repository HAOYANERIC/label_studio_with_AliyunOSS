#!/usr/bin/env python3
"""
处理所有 parquet 文件，提取图片并上传到 OSS
"""

import logging
from parquet_processor import ParquetImageProcessor
from config import TARGET_DIRECTORIES

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """处理所有文件"""
    if not TARGET_DIRECTORIES:
        logger.error("配置中没有指定目标目录")
        return
    
    target_dir = TARGET_DIRECTORIES[0]
    logger.info("=" * 80)
    logger.info("开始处理所有 parquet 文件")
    logger.info("=" * 80)
    logger.info(f"目标目录: {target_dir}")
    
    try:
        # 初始化处理器
        processor = ParquetImageProcessor()
        
        # 使用 process_directory 方法处理整个目录
        logger.info(f"开始处理目录: {target_dir}")
        processor.process_directory(target_dir)
        
        logger.info("")
        logger.info("=" * 80)
        logger.info("所有文件处理完成")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"发生错误: {e}", exc_info=True)


if __name__ == '__main__':
    main()
