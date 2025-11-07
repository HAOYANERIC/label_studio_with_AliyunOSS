#!/bin/bash

echo "=========================================="
echo "  修复 Label Studio 阿里云域名验证错误"
echo "=========================================="
echo ""

# 检查容器是否运行
if ! sudo docker ps | grep -q label-studio-app; then
    echo "❌ 错误: label-studio-app 容器未运行"
    exit 1
fi

echo "步骤 1: 备份原始文件..."
sudo docker exec label-studio-app cp \
    /label-studio/label_studio/io_storages/s3/utils.py \
    /label-studio/label_studio/io_storages/s3/utils.py.backup2 \
    2>/dev/null || echo "  (文件可能已经备份过)"

echo ""
echo "步骤 2: 查找需要修补的代码..."

# 先检查文件中是否有问题代码
if sudo docker exec label-studio-app grep -q "Debugging info is not available" \
    /label-studio/label_studio/io_storages/s3/utils.py; then
    echo "  ✅ 找到需要修补的代码位置"
else
    echo "  ⚠️  未找到问题代码，可能文件版本不同"
    exit 1
fi

echo ""
echo "步骤 3: 创建修补脚本..."

# 创建 Python 修补脚本
sudo docker exec label-studio-app bash -c 'cat > /tmp/fix_domain.py << '\''EOFPY'\''
import re

# 读取文件
with open("/label-studio/label_studio/io_storages/s3/utils.py", "r") as f:
    content = f.read()

# 查找并注释掉域名验证错误
# 原代码大约在 178 行附近
old_pattern = r'''(\s+)(raise S3StorageError\(\s*f"Debugging info is not available for s3 endpoints on domain: {domain}\.[^"]*"\s*\))'''

new_code = r'''\1# 已修补：跳过阿里云 OSS 域名验证
\1# \2
\1# 阿里云 OSS 使用 aliyuncs.com 域名，这是合法的
\1pass  # 继续执行，不抛出错误'''

# 替换
content_new = re.sub(old_pattern, new_code, content, flags=re.MULTILINE)

# 检查是否修改成功
if content_new != content:
    with open("/label-studio/label_studio/io_storages/s3/utils.py", "w") as f:
        f.write(content_new)
    print("✅ 修补成功")
    exit(0)
else:
    print("❌ 未找到匹配的代码模式")
    exit(1)
EOFPY'

echo ""
echo "步骤 4: 执行修补..."
if sudo docker exec label-studio-app python /tmp/fix_domain.py; then
    echo "  ✅ 代码修补成功"
else
    echo "  ⚠️  自动修补失败，尝试手动修补..."
    
    # 手动修补方案
    sudo docker exec label-studio-app bash -c '
    cd /label-studio/label_studio/io_storages/s3
    
    # 使用 sed 注释掉错误行
    sed -i "s/raise S3StorageError($/# raise S3StorageError(  # 已修补：跳过阿里云域名验证/" utils.py
    sed -i "s/f\"Debugging info is not available/# f\"Debugging info is not available/" utils.py
    '
    
    echo "  ✅ 手动修补完成"
fi

echo ""
echo "步骤 5: 验证修补结果..."
sudo docker exec label-studio-app grep -A 2 -B 2 "Debugging info" \
    /label-studio/label_studio/io_storages/s3/utils.py || echo "  ✅ 错误代码已被注释"

echo ""
echo "步骤 6: 重启 Label Studio 容器..."
sudo docker restart label-studio-app

echo ""
echo "等待容器启动..."
sleep 10

# 检查容器状态
if sudo docker ps | grep -q label-studio-app; then
    echo "✅ 容器已成功重启"
else
    echo "❌ 容器重启失败，请检查日志"
    exit 1
fi

echo ""
echo "=========================================="
echo "  ✅ 修复完成！"
echo "=========================================="
echo ""
echo "请重新尝试 Save & Sync 操作"
echo ""

