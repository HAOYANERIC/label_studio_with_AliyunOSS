"""
主程序入口
用法：
1. 从配置文件读取数据集列表批量传输
2. 从命令行参数指定单个数据集传输
3. 交互式添加数据集
"""

import sys
import argparse
from typing import List, Dict
import config
from utils import setup_logger, parse_hf_url
from stream_transfer import StreamTransfer

logger = setup_logger(config.LOG_FILE, config.LOG_LEVEL)


def transfer_from_config():
    """从配置文件读取并传输数据集"""
    logger.info("从配置文件读取数据集列表")
    
    if not config.DATASETS:
        logger.error("配置文件中未找到数据集")
        return
    
    # 显示数据集列表
    print("\n将要传输的数据集:")
    print("="*80)
    for idx, dataset in enumerate(config.DATASETS, 1):
        print(f"{idx}. {dataset['name']}")
        print(f"   类型: {dataset['type']}")
        print(f"   路径: {dataset.get('path', '整个仓库')}")
        print(f"   OSS前缀: {dataset['oss_prefix']}")
        print()
    print("="*80)
    
    # 确认
    response = input("\n是否开始传输? (yes/no): ").strip().lower()
    if response not in ['yes', 'y']:
        print("已取消")
        return
    
    # 开始传输
    transfer = StreamTransfer(
        mirror=config.DEFAULT_MIRROR,
        skip_existing=True,
        max_workers=config.STREAM_CONFIG['max_workers']
    )
    
    all_stats = transfer.transfer_batch(config.DATASETS)
    
    # 保存结果到文件
    import json
    with open('transfer_results.json', 'w', encoding='utf-8') as f:
        json.dump(all_stats, f, indent=2, ensure_ascii=False)
    
    logger.info("传输结果已保存到: transfer_results.json")


def transfer_from_url(url: str, oss_prefix: str = None):
    """从 HF URL 传输数据集"""
    logger.info(f"解析 URL: {url}")
    
    try:
        parsed = parse_hf_url(url)
        
        if not oss_prefix:
            # 自动生成 OSS 前缀
            repo_name_safe = parsed['repo'].replace('/', '_')
            if parsed['path']:
                path_safe = parsed['path'].replace('/', '_')
                oss_prefix = f"huggingface/{repo_name_safe}_{path_safe}"
            else:
                oss_prefix = f"huggingface/{repo_name_safe}"
        
        print(f"\n数据集信息:")
        print(f"  仓库: {parsed['repo']}")
        print(f"  类型: {parsed['type']}")
        print(f"  路径: {parsed['path'] or '整个仓库'}")
        print(f"  分支: {parsed['branch']}")
        print(f"  OSS前缀: {oss_prefix}")
        
        # 确认
        response = input("\n是否开始传输? (yes/no): ").strip().lower()
        if response not in ['yes', 'y']:
            print("已取消")
            return
        
        # 开始传输
        transfer = StreamTransfer(
            mirror=config.DEFAULT_MIRROR,
            skip_existing=True,
            max_workers=config.STREAM_CONFIG['max_workers']
        )
        
        stats = transfer.transfer_repo(
            repo_name=parsed['repo'],
            oss_prefix=oss_prefix,
            path=parsed['path'],
            branch=parsed['branch']
        )
        
        # 保存结果
        import json
        with open('transfer_results.json', 'w', encoding='utf-8') as f:
            json.dump([stats], f, indent=2, ensure_ascii=False)
        
        logger.info("传输结果已保存到: transfer_results.json")
        
    except Exception as e:
        logger.error(f"解析 URL 失败: {e}")
        sys.exit(1)


def interactive_mode():
    """交互式模式"""
    print("\n" + "="*80)
    print("Hugging Face → 阿里云 OSS 传输工具 (交互式模式)")
    print("="*80)
    
    datasets = []
    
    while True:
        print(f"\n当前已添加 {len(datasets)} 个数据集")
        print("\n选项:")
        print("  1. 添加数据集")
        print("  2. 查看数据集列表")
        print("  3. 删除数据集")
        print("  4. 开始传输")
        print("  5. 退出")
        
        choice = input("\n请选择 (1-5): ").strip()
        
        if choice == '1':
            # 添加数据集
            print("\n添加数据集:")
            url = input("  Hugging Face URL: ").strip()
            
            try:
                parsed = parse_hf_url(url)
                
                # 生成 OSS 前缀
                repo_name_safe = parsed['repo'].replace('/', '_')
                if parsed['path']:
                    path_safe = parsed['path'].replace('/', '_')
                    default_prefix = f"huggingface/{repo_name_safe}_{path_safe}"
                else:
                    default_prefix = f"huggingface/{repo_name_safe}"
                
                oss_prefix = input(f"  OSS前缀 [{default_prefix}]: ").strip()
                if not oss_prefix:
                    oss_prefix = default_prefix
                
                datasets.append({
                    'name': parsed['repo'],
                    'type': parsed['type'],
                    'path': parsed['path'],
                    'branch': parsed['branch'],
                    'oss_prefix': oss_prefix
                })
                
                print(f"✓ 已添加: {parsed['repo']}")
                
            except Exception as e:
                print(f"✗ 解析失败: {e}")
        
        elif choice == '2':
            # 查看列表
            if not datasets:
                print("\n暂无数据集")
            else:
                print("\n数据集列表:")
                print("="*80)
                for idx, ds in enumerate(datasets, 1):
                    print(f"{idx}. {ds['name']}")
                    print(f"   类型: {ds['type']}")
                    print(f"   路径: {ds.get('path', '整个仓库')}")
                    print(f"   OSS: {ds['oss_prefix']}")
                    print()
        
        elif choice == '3':
            # 删除数据集
            if not datasets:
                print("\n暂无数据集")
            else:
                try:
                    idx = int(input("输入要删除的序号: ").strip()) - 1
                    if 0 <= idx < len(datasets):
                        removed = datasets.pop(idx)
                        print(f"✓ 已删除: {removed['name']}")
                    else:
                        print("✗ 序号无效")
                except:
                    print("✗ 输入无效")
        
        elif choice == '4':
            # 开始传输
            if not datasets:
                print("\n请先添加数据集")
            else:
                print(f"\n将传输 {len(datasets)} 个数据集")
                response = input("确认开始? (yes/no): ").strip().lower()
                
                if response in ['yes', 'y']:
                    transfer = StreamTransfer(
                        mirror=config.DEFAULT_MIRROR,
                        skip_existing=True,
                        max_workers=config.STREAM_CONFIG['max_workers']
                    )
                    
                    all_stats = transfer.transfer_batch(datasets)
                    
                    # 保存结果
                    import json
                    with open('transfer_results.json', 'w', encoding='utf-8') as f:
                        json.dump(all_stats, f, indent=2, ensure_ascii=False)
                    
                    logger.info("传输结果已保存到: transfer_results.json")
                    break
        
        elif choice == '5':
            # 退出
            print("\n再见!")
            break
        
        else:
            print("\n无效选项")


def test_mode():
    """测试模式 - 只列出文件，不实际传输"""
    print("\n" + "="*80)
    print("测试模式 - 列出文件信息（不实际传输）")
    print("="*80)
    
    from hf_downloader import HFDownloader
    
    downloader = HFDownloader()
    
    for dataset in config.DATASETS:
        print(f"\n数据集: {dataset['name']}")
        print(f"路径: {dataset.get('path', '整个仓库')}")
        print("-" * 80)
        
        files = downloader.list_repo_files(
            dataset['name'],
            dataset.get('path')
        )
        
        if files:
            print(f"共 {len(files)} 个文件")
            print("\n前 10 个文件:")
            for f in files[:10]:
                from utils import format_bytes
                print(f"  {f['path']:60s} {format_bytes(f['size']):>10s}")
            
            if len(files) > 10:
                print(f"  ... 还有 {len(files) - 10} 个文件")
        else:
            print("未找到文件")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Hugging Face → 阿里云 OSS 传输工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 从配置文件传输
  python3 main.py --config
  
  # 从 URL 传输
  python3 main.py --url "https://huggingface.co/datasets/mnist"
  
  # 交互式模式
  python3 main.py --interactive
  
  # 测试模式（只列出文件）
  python3 main.py --test
        """
    )
    
    parser.add_argument('--config', action='store_true',
                       help='从配置文件读取数据集列表')
    parser.add_argument('--url', type=str,
                       help='从 Hugging Face URL 传输')
    parser.add_argument('--oss-prefix', type=str,
                       help='指定 OSS 存储前缀（配合 --url 使用）')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='交互式模式')
    parser.add_argument('--test', action='store_true',
                       help='测试模式（只列出文件，不传输）')
    
    args = parser.parse_args()
    
    if args.test:
        test_mode()
    elif args.config:
        transfer_from_config()
    elif args.url:
        transfer_from_url(args.url, args.oss_prefix)
    elif args.interactive:
        interactive_mode()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()

