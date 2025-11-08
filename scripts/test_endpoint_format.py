#!/usr/bin/env python3
"""测试 Label Studio 需要的正确 endpoint 格式"""

import boto3
from botocore.exceptions import ClientError

# OSS 配置
ACCESS_KEY = 'YOUR_ACCESS_KEY_ID'  # 请替换为您的 AccessKey ID
SECRET_KEY = 'YOUR_SECRET_ACCESS_KEY'  # 请替换为您的 Secret Key
BUCKET_NAME = 'gen-benchmark'
REGION = 'us-east-1'

# 测试不同的 endpoint 格式
test_cases = [
    {
        'name': '不带协议（Label Studio 界面输入）',
        'endpoint': 'oss-cn-shanghai.aliyuncs.com',
        'note': '这会导致 ValueError: Invalid endpoint'
    },
    {
        'name': '带 https:// 协议',
        'endpoint': 'https://oss-cn-shanghai.aliyuncs.com',
        'note': '正确格式'
    },
    {
        'name': '带 http:// 协议（不安全）',
        'endpoint': 'http://oss-cn-shanghai.aliyuncs.com',
        'note': '测试看是否可行'
    }
]

print("=" * 80)
print("测试不同 Endpoint 格式的连接")
print("=" * 80)

for i, test in enumerate(test_cases, 1):
    print(f"\n[测试 {i}/{len(test_cases)}] {test['name']}")
    print(f"Endpoint: {test['endpoint']}")
    print(f"说明: {test['note']}")
    print("-" * 80)
    
    try:
        # 模拟 Label Studio 的配置方式
        session = boto3.Session(
            aws_access_key_id=ACCESS_KEY,
            aws_secret_access_key=SECRET_KEY
        )
        
        settings = {
            'region_name': REGION,
            'endpoint_url': test['endpoint']
        }
        
        # 尝试创建 client
        client = session.client(
            's3',
            config=boto3.session.Config(
                signature_version='s3v4',
                s3={'addressing_style': 'virtual'}
            ),
            **settings
        )
        
        print("✅ Client 创建成功")
        
        # 尝试列出对象
        response = client.list_objects_v2(Bucket=BUCKET_NAME, MaxKeys=3)
        
        if 'Contents' in response:
            count = len(response['Contents'])
            print(f"✅ 成功列出 {count} 个对象：")
            for obj in response['Contents'][:3]:
                print(f"   - {obj['Key']} ({obj['Size']} bytes)")
        else:
            print("⚠️  Bucket 为空")
            
    except ValueError as e:
        print(f"❌ ValueError: {e}")
        print(f"   这是 boto3 在创建 client 时抛出的错误")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        print(f"❌ AWS 错误: {error_code}")
        print(f"   详情: {e.response['Error']['Message']}")
    except Exception as e:
        print(f"❌ 其他错误: {type(e).__name__}: {e}")

print("\n" + "=" * 80)
print("结论:")
print("=" * 80)
print("Label Studio 的 S3 Endpoint 字段必须填写完整的 URL，包括协议部分。")
print()
print("正确格式: https://oss-cn-shanghai.aliyuncs.com")
print("错误格式: oss-cn-shanghai.aliyuncs.com")
print()
print("这是因为 boto3 的 endpoint_url 参数要求完整的 URL 格式。")
print("=" * 80)

