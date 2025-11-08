#!/usr/bin/env python3
"""
OSS 权限诊断工具
帮助确定 RAM 用户具体缺少哪些权限
"""

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
import sys

# OSS 配置
ENDPOINT = 'https://oss-cn-shanghai.aliyuncs.com'
ACCESS_KEY_ID = 'YOUR_ACCESS_KEY_ID'  # 请替换为您的 AccessKey ID
SECRET_ACCESS_KEY = 'YOUR_SECRET_ACCESS_KEY'  # 请替换为您的 Secret Key
BUCKET_NAME = 'gen-benchmark'
REGION = 'us-east-1'

print("=" * 70)
print(" OSS 权限诊断工具")
print("=" * 70)
print(f"RAM 用户: label_studio_benchmark_1@1257348015377049.onaliyun.com")
print(f"Bucket: {BUCKET_NAME}")
print(f"Endpoint: {ENDPOINT}")
print("=" * 70)

# 创建客户端
s3_client = boto3.client(
    's3',
    endpoint_url=ENDPOINT,
    aws_access_key_id=ACCESS_KEY_ID,
    aws_secret_access_key=SECRET_ACCESS_KEY,
    config=Config(signature_version='s3v4'),
    region_name=REGION
)

# 权限测试列表
permission_tests = [
    {
        'name': 'ListBuckets',
        'description': '列出所有 Bucket',
        'oss_action': 'oss:ListBuckets',
        'test': lambda: s3_client.list_buckets()
    },
    {
        'name': 'HeadBucket',
        'description': f'检查 Bucket "{BUCKET_NAME}" 是否存在',
        'oss_action': 'oss:GetBucketInfo',
        'test': lambda: s3_client.head_bucket(Bucket=BUCKET_NAME)
    },
    {
        'name': 'ListObjects',
        'description': f'列出 Bucket "{BUCKET_NAME}" 中的对象',
        'oss_action': 'oss:ListObjects',
        'test': lambda: s3_client.list_objects_v2(Bucket=BUCKET_NAME, MaxKeys=1)
    },
    {
        'name': 'GetBucketLocation',
        'description': f'获取 Bucket "{BUCKET_NAME}" 的位置',
        'oss_action': 'oss:GetBucketLocation',
        'test': lambda: s3_client.get_bucket_location(Bucket=BUCKET_NAME)
    },
]

results = []
missing_permissions = []

print("\n🔍 开始权限检测...\n")

for i, test in enumerate(permission_tests, 1):
    print(f"[{i}/{len(permission_tests)}] 测试 {test['name']}: {test['description']}")
    print(f"    所需权限: {test['oss_action']}")
    
    try:
        test['test']()
        print(f"    结果: ✅ 通过\n")
        results.append((test['name'], True, None))
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_msg = e.response['Error'].get('Message', '')
        print(f"    结果: ❌ 失败")
        print(f"    错误: {error_code} - {error_msg}\n")
        results.append((test['name'], False, error_code))
        missing_permissions.append(test['oss_action'])
    except Exception as e:
        print(f"    结果: ❌ 失败")
        print(f"    错误: {str(e)}\n")
        results.append((test['name'], False, str(e)))
        missing_permissions.append(test['oss_action'])

# 输出总结
print("=" * 70)
print(" 诊断结果总结")
print("=" * 70)

passed = sum(1 for _, status, _ in results if status)
failed = len(results) - passed

print(f"\n✅ 通过: {passed}/{len(results)}")
print(f"❌ 失败: {failed}/{len(results)}")

if failed > 0:
    print(f"\n⚠️  检测到权限问题！")
    print(f"\n📋 缺少的权限（推测）:")
    for perm in missing_permissions:
        print(f"   - {perm}")
    
    print(f"\n" + "=" * 70)
    print(" 🔧 解决方案")
    print("=" * 70)
    
    print("""
方法 1: 快速解决（推荐给 Label Studio）
--------------------------------------
1. 访问 RAM 控制台: https://ram.console.aliyun.com/users
2. 找到用户: label_studio_benchmark_1
3. 点击「添加权限」
4. 选择系统策略: AliyunOSSReadOnlyAccess
5. 点击「确定」

等待 1-2 分钟后重新运行此脚本验证。

方法 2: 自定义精确权限（高级）
--------------------------------------
创建自定义策略，只授予以下权限:
""")
    
    # 生成自定义策略 JSON
    actions = list(set(missing_permissions))
    actions.extend(['oss:GetObject', 'oss:GetObjectAcl', 'oss:HeadObject'])
    
    policy = {
        "Version": "1",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "oss:ListBuckets",
                    "oss:GetBucketInfo",
                    "oss:GetBucketAcl"
                ],
                "Resource": ["acs:oss:*:*:*"]
            },
            {
                "Effect": "Allow",
                "Action": list(set([
                    "oss:ListObjects",
                    "oss:GetObject",
                    "oss:GetObjectAcl",
                    "oss:HeadObject",
                    "oss:GetBucketLocation"
                ])),
                "Resource": [
                    f"acs:oss:*:*:{BUCKET_NAME}",
                    f"acs:oss:*:*:{BUCKET_NAME}/*"
                ]
            }
        ]
    }
    
    import json
    print(json.dumps(policy, indent=2, ensure_ascii=False))
    
    print(f"""
将上述 JSON 保存为自定义策略，然后授予用户。

方法 3: 临时测试（使用主账号 AccessKey）
--------------------------------------
如果急需验证 Label Studio 配置是否正确，可以临时使用主账号的
AccessKey（具有完整权限），但生产环境强烈建议使用 RAM 子账号！
""")

else:
    print(f"\n🎉 所有权限检查通过！")
    print(f"\n您的 RAM 用户配置正确，可以正常访问 OSS。")
    print(f"\n📋 Label Studio 配置:")
    print(f"   Storage Type: Amazon S3")
    print(f"   Bucket Name: {BUCKET_NAME}")
    print(f"   Region Name: {REGION}")
    print(f"   S3 Endpoint: oss-cn-shanghai.aliyuncs.com")
    print(f"   Access Key ID: {ACCESS_KEY_ID}")
    print(f"   Secret Access Key: {SECRET_ACCESS_KEY}")
    print(f"   ☑️ Use pre-signed URLs")

print("\n" + "=" * 70)

