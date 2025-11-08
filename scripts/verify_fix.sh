#!/bin/bash

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║           🔍 验证 OSS 集成修复状态                              ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# 1. 检查容器状态
echo "1️⃣  检查容器状态..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
sudo docker ps | grep label-studio-app
if [ $? -eq 0 ]; then
    echo "✅ Label Studio 应用容器运行中"
else
    echo "❌ Label Studio 应用容器未运行"
    exit 1
fi
echo ""

# 2. 检查数据库配置
echo "2️⃣  检查数据库配置..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio \
  -c "SELECT id, bucket, use_blob_urls, regex_filter FROM io_storages_s3importstorage;" \
  2>/dev/null

if [ $? -eq 0 ]; then
    echo "✅ 数据库查询成功"
else
    echo "❌ 数据库查询失败"
fi
echo ""

# 3. 检查源码修补
echo "3️⃣  检查源码修补..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
PATCH_COUNT=$(sudo docker exec label-studio-app grep -c "PATCHED" \
  /label-studio/label_studio/io_storages/s3/utils.py 2>/dev/null)

if [ "$PATCH_COUNT" -ge 1 ]; then
    echo "✅ 源码修补已应用 (找到 $PATCH_COUNT 处修补标记)"
else
    echo "❌ 源码修补未找到"
fi
echo ""

# 4. 检查域名白名单修补
echo "4️⃣  检查域名白名单修补..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
DOMAIN_PATCH=$(sudo docker exec label-studio-app grep -A 2 "跳过阿里云域名验证" \
  /label-studio/label_studio/io_storages/s3/utils.py 2>/dev/null | grep -c "pass")

if [ "$DOMAIN_PATCH" -ge 1 ]; then
    echo "✅ 域名白名单修补已应用"
else
    echo "❌ 域名白名单修补未找到"
fi
echo ""

# 5. 测试 OSS 连接
echo "5️⃣  测试 OSS 连接..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 << 'PYEOF'
import boto3
from botocore.config import Config

config = Config(s3={'addressing_style': 'virtual'})
s3 = boto3.client(
    's3',
    endpoint_url='https://oss-cn-shanghai.aliyuncs.com',
    aws_access_key_id='YOUR_ACCESS_KEY_ID',  # 请替换为您的 AccessKey ID
    aws_secret_access_key='YOUR_SECRET_ACCESS_KEY',  # 请替换为您的 Secret Key
    region_name='us-east-1',
    config=config
)

try:
    response = s3.list_objects_v2(Bucket='gen-benchmark', Prefix='Computer/', MaxKeys=5)
    count = len(response.get('Contents', []))
    print(f"✅ OSS 连接成功，找到 {count} 个文件")
    for obj in response.get('Contents', [])[:3]:
        print(f"   - {obj['Key']}")
except Exception as e:
    print(f"❌ OSS 连接失败: {e}")
PYEOF
echo ""

# 总结
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                    ✅ 验证完成                                  ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📌 下一步："
echo "   1. 访问 http://8.130.179.223"
echo "   2. Settings → Cloud Storage"
echo "   3. 点击 Sync Storage 按钮"
echo "   4. 等待同步完成"
echo ""

