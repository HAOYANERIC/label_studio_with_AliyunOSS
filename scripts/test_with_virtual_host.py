#!/usr/bin/env python3
"""
测试使用虚拟托管样式访问阿里云 OSS
"""

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError

# 配置信息
ACCESS_KEY_ID = 'YOUR_ACCESS_KEY_ID'  # 请替换为您的 AccessKey ID
SECRET_ACCESS_KEY = 'YOUR_SECRET_ACCESS_KEY'  # 请替换为您的 Secret Key
ENDPOINT = 'https://oss-cn-shanghai.aliyuncs.com'
BUCKET_NAME = 'gen-benchmark'
REGION = 'us-east-1'

print("=" * 70)
print(" 测试虚拟托管样式访问 OSS")
print("=" * 70)
print(f"Endpoint: {ENDPOINT}")
print(f"Bucket: {BUCKET_NAME}")
print(f"Addressing Style: virtual")
print("=" * 70)
print()

# 创建 S3 客户端，使用虚拟托管样式
s3_client = boto3.client(
    's3',
    aws_access_key_id=ACCESS_KEY_ID,
    aws_secret_access_key=SECRET_ACCESS_KEY,
    endpoint_url=ENDPOINT,
    region_name=REGION,
    config=Config(
        signature_version='s3v4',
        s3={
            'addressing_style': 'virtual'  # 使用虚拟托管样式
        }
    )
)

print("🔍 开始测试...")
print()

# 测试 1: HeadBucket
print("[1/4] 测试 HeadBucket: 检查 Bucket 是否存在")
print(f"    所需权限: oss:GetBucketInfo")
try:
    response = s3_client.head_bucket(Bucket=BUCKET_NAME)
    print(f"    结果: ✅ 通过")
    print(f"    HTTP 状态码: {response['ResponseMetadata']['HTTPStatusCode']}")
except ClientError as e:
    error_code = e.response['Error']['Code']
    error_msg = e.response['Error'].get('Message', 'Unknown error')
    print(f"    结果: ❌ 失败")
    print(f"    错误: {error_code} - {error_msg}")
except Exception as e:
    print(f"    结果: ❌ 失败")
    print(f"    错误: {str(e)}")
print()

# 测试 2: ListObjectsV2
print("[2/4] 测试 ListObjectsV2: 列出 Bucket 中的对象")
print(f"    所需权限: oss:ListObjects")
try:
    response = s3_client.list_objects_v2(Bucket=BUCKET_NAME, MaxKeys=5)
    count = response.get('KeyCount', 0)
    print(f"    结果: ✅ 通过")
    print(f"    找到 {count} 个对象")
    if count > 0:
        print(f"    前几个对象:")
        for obj in response.get('Contents', [])[:3]:
            print(f"      - {obj['Key']}")
except ClientError as e:
    error_code = e.response['Error']['Code']
    error_msg = e.response['Error'].get('Message', 'Unknown error')
    print(f"    结果: ❌ 失败")
    print(f"    错误: {error_code} - {error_msg}")
except Exception as e:
    print(f"    结果: ❌ 失败")
    print(f"    错误: {str(e)}")
print()

# 测试 3: GetBucketLocation
print("[3/4] 测试 GetBucketLocation: 获取 Bucket 的位置")
print(f"    所需权限: oss:GetBucketLocation")
try:
    response = s3_client.get_bucket_location(Bucket=BUCKET_NAME)
    location = response.get('LocationConstraint', 'us-east-1')
    print(f"    结果: ✅ 通过")
    print(f"    位置: {location}")
except ClientError as e:
    error_code = e.response['Error']['Code']
    error_msg = e.response['Error'].get('Message', 'Unknown error')
    print(f"    结果: ❌ 失败")
    print(f"    错误: {error_code} - {error_msg}")
except Exception as e:
    print(f"    结果: ❌ 失败")
    print(f"    错误: {str(e)}")
print()

# 测试 4: 生成预签名 URL
print("[4/4] 测试生成预签名 URL")
try:
    # 先获取一个对象的 Key
    response = s3_client.list_objects_v2(Bucket=BUCKET_NAME, MaxKeys=1)
    if response.get('KeyCount', 0) > 0:
        key = response['Contents'][0]['Key']
        url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': BUCKET_NAME, 'Key': key},
            ExpiresIn=3600
        )
        print(f"    结果: ✅ 通过")
        print(f"    对象: {key}")
        print(f"    URL 长度: {len(url)} 字符")
        print(f"    URL 预览: {url[:100]}...")
    else:
        print(f"    结果: ⚠️  跳过 (Bucket 为空)")
except ClientError as e:
    error_code = e.response['Error']['Code']
    error_msg = e.response['Error'].get('Message', 'Unknown error')
    print(f"    结果: ❌ 失败")
    print(f"    错误: {error_code} - {error_msg}")
except Exception as e:
    print(f"    结果: ❌ 失败")
    print(f"    错误: {str(e)}")
print()

print("=" * 70)
print(" 测试完成")
print("=" * 70)

