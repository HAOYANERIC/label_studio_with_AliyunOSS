"""
流式传输核心模块
实现 Hugging Face → OSS 的流式传输
不落盘，直接从 HF 下载流传输到 OSS
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
import config
from utils import setup_logger, format_bytes, ProgressTracker
from hf_downloader import HFDownloader
from oss_uploader import OSSUploader

logger = setup_logger()


class StreamTransfer:
    """流式传输管理器"""
    
    def __init__(self, mirror='hf-mirror', skip_existing=True, max_workers=3):
        """
        初始化传输管理器
        
        Args:
            mirror: HF 镜像选择
            skip_existing: 是否跳过已存在的文件
            max_workers: 并发工作线程数
        """
        self.downloader = HFDownloader(mirror=mirror)
        self.uploader = OSSUploader()
        self.skip_existing = skip_existing
        self.max_workers = max_workers
        
        logger.info(f"初始化流式传输管理器 (并发数: {max_workers}, 跳过已存在: {skip_existing})")
    
    def transfer_file(self, repo_name: str, file_info: Dict, oss_prefix: str, 
                     branch: str = 'main') -> Dict:
        """
        传输单个文件
        
        Args:
            repo_name: HF 仓库名称
            file_info: 文件信息字典
            oss_prefix: OSS 存储前缀
            branch: 分支名称
            
        Returns:
            传输结果 {'success': bool, 'file': str, 'size': int, 'time': float}
        """
        file_path = file_info['path']
        file_size = file_info['size']
        
        # 构建 OSS 路径
        oss_path = f"{oss_prefix}/{file_path}"
        
        # 检查是否已存在
        if self.skip_existing and self.uploader.file_exists(oss_path):
            existing_size = self.uploader.get_file_size(oss_path)
            if existing_size == file_size:
                logger.info(f"跳过已存在文件: {file_path}")
                return {
                    'success': True,
                    'file': file_path,
                    'size': file_size,
                    'time': 0,
                    'skipped': True
                }
        
        # 开始传输
        start_time = time.time()
        
        try:
            # 获取下载流
            data_stream = self.downloader.download_file_stream(
                repo_name, 
                file_path, 
                branch
            )
            
            # 流式上传到 OSS
            success = self.uploader.upload_stream(
                oss_path, 
                data_stream, 
                file_size
            )
            
            elapsed = time.time() - start_time
            
            if success:
                speed = file_size / elapsed if elapsed > 0 else 0
                logger.info(f"传输成功: {file_path} ({format_bytes(file_size)}, "
                          f"{format_bytes(speed)}/s, {elapsed:.1f}s)")
                return {
                    'success': True,
                    'file': file_path,
                    'size': file_size,
                    'time': elapsed,
                    'skipped': False
                }
            else:
                logger.error(f"传输失败: {file_path}")
                return {
                    'success': False,
                    'file': file_path,
                    'size': 0,
                    'time': elapsed,
                    'error': 'Upload failed'
                }
                
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"传输异常: {file_path}, {e}")
            return {
                'success': False,
                'file': file_path,
                'size': 0,
                'time': elapsed,
                'error': str(e)
            }
    
    def transfer_repo(self, repo_name: str, oss_prefix: str, 
                     path: str = None, branch: str = 'main') -> Dict:
        """
        传输整个仓库或仓库中的特定文件夹
        
        Args:
            repo_name: HF 仓库名称
            oss_prefix: OSS 存储前缀
            path: 子路径（None 表示整个仓库）
            branch: 分支名称
            
        Returns:
            传输统计信息
        """
        logger.info(f"="*60)
        logger.info(f"开始传输: {repo_name}" + (f" (路径: {path})" if path else " (整个仓库)"))
        logger.info(f"目标 OSS: {oss_prefix}")
        logger.info(f"="*60)
        
        # 1. 列出所有文件
        logger.info("步骤 1/3: 列出文件...")
        files = self.downloader.list_repo_files(repo_name, path, branch)
        
        if not files:
            logger.warning("未找到任何文件")
            return {
                'success': False,
                'total_files': 0,
                'error': 'No files found'
            }
        
        total_size = sum(f['size'] for f in files)
        logger.info(f"共 {len(files)} 个文件，总大小: {format_bytes(total_size)}")
        
        # 2. 并发传输
        logger.info(f"步骤 2/3: 开始传输 (并发数: {self.max_workers})...")
        
        tracker = ProgressTracker(len(files), total_size)
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_file = {
                executor.submit(
                    self.transfer_file, 
                    repo_name, 
                    file_info, 
                    oss_prefix, 
                    branch
                ): file_info for file_info in files
            }
            
            # 处理完成的任务
            for future in as_completed(future_to_file):
                file_info = future_to_file[future]
                
                try:
                    result = future.result()
                    results.append(result)
                    
                    if result['success']:
                        tracker.complete_file(result['size'])
                    else:
                        tracker.fail_file()
                    
                    # 打印进度
                    tracker.print_progress()
                    
                except Exception as e:
                    logger.error(f"任务异常: {file_info['path']}, {e}")
                    tracker.fail_file()
                    results.append({
                        'success': False,
                        'file': file_info['path'],
                        'error': str(e)
                    })
        
        print()  # 换行
        
        # 3. 统计结果
        logger.info("步骤 3/3: 统计结果...")
        
        success_count = sum(1 for r in results if r['success'])
        failed_count = sum(1 for r in results if not r['success'])
        skipped_count = sum(1 for r in results if r.get('skipped', False))
        total_transferred = sum(r['size'] for r in results if r['success'])
        total_time = sum(r['time'] for r in results)
        
        avg_speed = total_transferred / total_time if total_time > 0 else 0
        
        stats = {
            'success': failed_count == 0,
            'repo_name': repo_name,
            'path': path,
            'oss_prefix': oss_prefix,
            'total_files': len(files),
            'success_files': success_count,
            'failed_files': failed_count,
            'skipped_files': skipped_count,
            'total_size': total_size,
            'transferred_size': total_transferred,
            'total_time': tracker.get_progress()['elapsed'],
            'avg_speed': format_bytes(avg_speed) + '/s',
            'failed_list': [r['file'] for r in results if not r['success']]
        }
        
        # 打印摘要
        logger.info("="*60)
        logger.info("传输完成")
        logger.info("="*60)
        logger.info(f"总文件数: {stats['total_files']}")
        logger.info(f"成功: {stats['success_files']}")
        logger.info(f"失败: {stats['failed_files']}")
        logger.info(f"跳过: {stats['skipped_files']}")
        logger.info(f"总大小: {format_bytes(stats['total_size'])}")
        logger.info(f"已传输: {format_bytes(stats['transferred_size'])}")
        logger.info(f"耗时: {stats['total_time']}")
        logger.info(f"平均速度: {stats['avg_speed']}")
        
        if stats['failed_files'] > 0:
            logger.warning(f"失败文件列表:")
            for f in stats['failed_list'][:10]:  # 只显示前10个
                logger.warning(f"  - {f}")
            if len(stats['failed_list']) > 10:
                logger.warning(f"  ... 还有 {len(stats['failed_list']) - 10} 个")
        
        logger.info("="*60)
        
        return stats
    
    def transfer_batch(self, datasets: List[Dict]) -> List[Dict]:
        """
        批量传输多个数据集
        
        Args:
            datasets: 数据集配置列表，每个包含 name, type, path, oss_prefix
            
        Returns:
            所有传输的统计信息列表
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"批量传输: {len(datasets)} 个数据集")
        logger.info(f"{'='*60}\n")
        
        all_stats = []
        
        for idx, dataset in enumerate(datasets, 1):
            logger.info(f"\n[{idx}/{len(datasets)}] 处理数据集: {dataset['name']}")
            
            stats = self.transfer_repo(
                repo_name=dataset['name'],
                oss_prefix=dataset['oss_prefix'],
                path=dataset.get('path'),
                branch=dataset.get('branch', 'main')
            )
            
            all_stats.append(stats)
        
        # 总体统计
        logger.info(f"\n{'='*60}")
        logger.info("批量传输完成 - 总体统计")
        logger.info(f"{'='*60}")
        
        total_files = sum(s['total_files'] for s in all_stats)
        total_success = sum(s['success_files'] for s in all_stats)
        total_failed = sum(s['failed_files'] for s in all_stats)
        total_size = sum(s['transferred_size'] for s in all_stats)
        
        logger.info(f"数据集总数: {len(datasets)}")
        logger.info(f"文件总数: {total_files}")
        logger.info(f"成功: {total_success}")
        logger.info(f"失败: {total_failed}")
        logger.info(f"总传输量: {format_bytes(total_size)}")
        logger.info(f"{'='*60}\n")
        
        return all_stats


if __name__ == '__main__':
    # 测试传输
    transfer = StreamTransfer(max_workers=2)
    
    # 测试传输一个小数据集
    stats = transfer.transfer_repo(
        repo_name='mnist',
        oss_prefix='huggingface/test_mnist',
        path=None,
        branch='main'
    )
    
    print("\n最终统计:")
    print(stats)

