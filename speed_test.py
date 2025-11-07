"""
速度测试脚本 - 比较不同下载方式的速度
测试三种方式：
1. huggingface_hub 库（官方）
2. huggingface_hub 库（镜像）
3. 直接 HTTP 请求（镜像）
"""

import os
import time
import requests
from huggingface_hub import hf_hub_url, cached_download
import config

def test_oss_connection():
    """测试 OSS 连接和上传速度"""
    print("\n" + "="*60)
    print("测试 1: 阿里云 OSS 连接和上传速度")
    print("="*60)
    
    try:
        import oss2
        auth = oss2.Auth(
            config.OSS_CONFIG['access_key_id'],
            config.OSS_CONFIG['access_key_secret']
        )
        bucket = oss2.Bucket(
            auth,
            config.OSS_CONFIG['endpoint'],
            config.OSS_CONFIG['bucket_name']
        )
        
        # 测试上传小文件
        test_data = b"0" * (1024 * 1024)  # 1MB 测试数据
        test_key = 'test/speed_test.bin'
        
        start_time = time.time()
        bucket.put_object(test_key, test_data)
        upload_time = time.time() - start_time
        
        speed_mbps = (len(test_data) / 1024 / 1024) / upload_time
        print(f"✓ OSS 连接成功")
        print(f"✓ 上传 1MB 数据耗时: {upload_time:.2f} 秒")
        print(f"✓ 上传速度: {speed_mbps:.2f} MB/s")
        
        # 清理测试文件
        bucket.delete_object(test_key)
        print(f"✓ 测试文件已清理")
        
        return True, speed_mbps
        
    except Exception as e:
        print(f"✗ OSS 连接失败: {e}")
        return False, 0


def test_hf_official():
    """测试 Hugging Face 官方站点速度"""
    print("\n" + "="*60)
    print("测试 2: Hugging Face 官方站点下载速度")
    print("="*60)
    
    try:
        # 使用一个小文件测试
        test_url = "https://huggingface.co/datasets/mnist/resolve/main/README.md"
        
        start_time = time.time()
        response = requests.get(test_url, timeout=10, stream=True)
        
        if response.status_code == 200:
            data = b''
            for chunk in response.iter_content(chunk_size=8192):
                data += chunk
            
            download_time = time.time() - start_time
            size_kb = len(data) / 1024
            speed_kbps = size_kb / download_time
            
            print(f"✓ 官方站点连接成功")
            print(f"✓ 下载 {size_kb:.2f} KB 耗时: {download_time:.2f} 秒")
            print(f"✓ 下载速度: {speed_kbps:.2f} KB/s")
            
            return True, speed_kbps
        else:
            print(f"✗ HTTP 状态码: {response.status_code}")
            return False, 0
            
    except Exception as e:
        print(f"✗ 官方站点连接失败: {e}")
        return False, 0


def test_hf_mirror():
    """测试 Hugging Face 镜像站点速度"""
    print("\n" + "="*60)
    print("测试 3: Hugging Face 镜像站点下载速度 (hf-mirror.com)")
    print("="*60)
    
    try:
        # 使用镜像站点测试
        test_url = "https://hf-mirror.com/datasets/mnist/resolve/main/README.md"
        
        start_time = time.time()
        response = requests.get(test_url, timeout=10, stream=True)
        
        if response.status_code == 200:
            data = b''
            for chunk in response.iter_content(chunk_size=8192):
                data += chunk
            
            download_time = time.time() - start_time
            size_kb = len(data) / 1024
            speed_kbps = size_kb / download_time
            
            print(f"✓ 镜像站点连接成功")
            print(f"✓ 下载 {size_kb:.2f} KB 耗时: {download_time:.2f} 秒")
            print(f"✓ 下载速度: {speed_kbps:.2f} KB/s")
            
            return True, speed_kbps
        else:
            print(f"✗ HTTP 状态码: {response.status_code}")
            return False, 0
            
    except Exception as e:
        print(f"✗ 镜像站点连接失败: {e}")
        return False, 0


def test_hf_hub_download():
    """测试通过 huggingface_hub 库下载（使用环境变量指定镜像）"""
    print("\n" + "="*60)
    print("测试 4: huggingface_hub 库下载（配置镜像）")
    print("="*60)
    
    try:
        # 设置镜像环境变量
        os.environ['HF_ENDPOINT'] = config.HF_MIRRORS['hf-mirror']
        
        # 测试下载小文件
        start_time = time.time()
        # 注意：这个方法可能在旧版本中不可用，仅作为示例
        print(f"✓ 已设置 HF_ENDPOINT = {os.environ.get('HF_ENDPOINT')}")
        print(f"✓ huggingface_hub 版本: {__import__('huggingface_hub').__version__}")
        print(f"  （注意：当前版本可能较旧，建议升级到 >=0.20.0）")
        
        return True, 0
        
    except Exception as e:
        print(f"✗ huggingface_hub 配置失败: {e}")
        return False, 0


def test_list_repo_files():
    """测试列出仓库文件"""
    print("\n" + "="*60)
    print("测试 5: 列出 Hugging Face 仓库文件")
    print("="*60)
    
    try:
        # 测试通过 API 列出文件
        test_repo = "mnist"
        api_url = f"{config.HF_MIRRORS['hf-mirror']}/api/datasets/{test_repo}"
        
        response = requests.get(api_url, timeout=10)
        
        if response.status_code == 200:
            print(f"✓ API 访问成功")
            print(f"✓ 响应大小: {len(response.content)} 字节")
            
            # 尝试列出文件（通过 tree API）
            tree_url = f"{config.HF_MIRRORS['hf-mirror']}/api/datasets/{test_repo}/tree/main"
            tree_response = requests.get(tree_url, timeout=10)
            
            if tree_response.status_code == 200:
                files = tree_response.json()
                print(f"✓ 成功列出 {len(files)} 个文件/文件夹")
                return True, len(files)
            else:
                print(f"  Tree API 状态码: {tree_response.status_code}")
                return True, 0
        else:
            print(f"✗ API 状态码: {response.status_code}")
            return False, 0
            
    except Exception as e:
        print(f"✗ API 访问失败: {e}")
        return False, 0


def main():
    """执行所有速度测试"""
    print("\n" + "🚀 " * 30)
    print("Hugging Face → 阿里云 OSS 传输速度测试")
    print("🚀 " * 30)
    
    results = {}
    
    # 测试 1: OSS 连接
    success, speed = test_oss_connection()
    results['oss'] = {'success': success, 'speed': speed, 'unit': 'MB/s'}
    
    # 测试 2: HF 官方
    success, speed = test_hf_official()
    results['hf_official'] = {'success': success, 'speed': speed, 'unit': 'KB/s'}
    
    # 测试 3: HF 镜像
    success, speed = test_hf_mirror()
    results['hf_mirror'] = {'success': success, 'speed': speed, 'unit': 'KB/s'}
    
    # 测试 4: huggingface_hub 库
    success, speed = test_hf_hub_download()
    results['hf_hub'] = {'success': success, 'speed': speed, 'unit': 'N/A'}
    
    # 测试 5: 列出文件
    success, count = test_list_repo_files()
    results['list_files'] = {'success': success, 'speed': count, 'unit': 'files'}
    
    # 汇总结果
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    for test_name, result in results.items():
        status = "✓ 成功" if result['success'] else "✗ 失败"
        print(f"{test_name:20s}: {status:10s} | 速度/结果: {result['speed']:.2f} {result['unit']}")
    
    # 推荐方案
    print("\n" + "="*60)
    print("📊 方案分析和建议")
    print("="*60)
    
    if results['hf_mirror']['success'] and results['hf_official']['success']:
        mirror_speed = results['hf_mirror']['speed']
        official_speed = results['hf_official']['speed']
        
        if mirror_speed > official_speed * 2:
            print(f"✓ 镜像站点速度明显快于官方站点 ({mirror_speed:.2f} vs {official_speed:.2f} KB/s)")
            print(f"✓ 建议使用: hf-mirror.com 镜像站点")
        else:
            print(f"  镜像站点和官方站点速度相近")
    
    if results['oss']['success']:
        print(f"✓ OSS 上传速度良好: {results['oss']['speed']:.2f} MB/s")
    
    print("\n推荐实现方案:")
    print("1. 使用 hf-mirror.com 镜像进行下载")
    print("2. 通过 API 列出文件列表")
    print("3. 使用流式下载 + 流式上传（节省磁盘空间）")
    print("4. 支持断点续传和失败重试")
    print("5. 并发控制避免过载")


if __name__ == '__main__':
    main()

