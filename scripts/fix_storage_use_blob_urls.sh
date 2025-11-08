#!/bin/bash

# Label Studio 云存储 use_blob_urls 配置修复脚本
# 用途：批量检查和修复图片/音频文件导入配置
# 作者：AI Assistant
# 日期：2025-11-08

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "Label Studio 云存储配置检查和修复工具"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. 检查当前配置
echo "1. 检查当前所有云存储配置..."
echo ""

sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "SELECT id, title, use_blob_urls, regex_filter FROM io_storages_s3importstorage ORDER BY id;"

echo ""

# 2. 查找问题配置
echo "2. 查找 use_blob_urls = false 的配置..."
echo ""

WRONG_CONFIGS=$(sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -t -c \
  "SELECT COUNT(*) FROM io_storages_s3importstorage WHERE use_blob_urls = false;")

WRONG_CONFIGS=$(echo $WRONG_CONFIGS | xargs)

if [ "$WRONG_CONFIGS" -eq 0 ]; then
    echo -e "${GREEN}✓ 所有配置正确！没有发现 use_blob_urls = false 的配置${NC}"
    echo ""
    exit 0
fi

echo -e "${YELLOW}⚠ 发现 $WRONG_CONFIGS 个配置的 use_blob_urls = false${NC}"
echo ""

sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "SELECT id, title, use_blob_urls, regex_filter FROM io_storages_s3importstorage WHERE use_blob_urls = false;"

echo ""

# 3. 询问是否修复
read -p "是否将这些配置的 use_blob_urls 修改为 true？(y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "操作已取消"
    exit 0
fi

# 4. 执行修复
echo ""
echo "3. 执行修复..."
echo ""

sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "UPDATE io_storages_s3importstorage SET use_blob_urls = true WHERE use_blob_urls = false;"

echo ""
echo -e "${GREEN}✓ 修复完成！${NC}"
echo ""

# 5. 验证修复结果
echo "4. 验证修复结果..."
echo ""

sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -c \
  "SELECT id, title, use_blob_urls, regex_filter FROM io_storages_s3importstorage ORDER BY id;"

echo ""

# 6. 检查是否还有问题
REMAINING_WRONG=$(sudo docker exec label-studio-postgres psql -U labelstudio -d labelstudio -t -c \
  "SELECT COUNT(*) FROM io_storages_s3importstorage WHERE use_blob_urls = false;")

REMAINING_WRONG=$(echo $REMAINING_WRONG | xargs)

if [ "$REMAINING_WRONG" -eq 0 ]; then
    echo -e "${GREEN}✓✓✓ 所有配置已修复！${NC}"
    echo ""
    echo "下一步："
    echo "1. 在 Label Studio UI 中点击 'Sync Storage' 重新同步"
    echo "2. 检查任务是否正常导入"
else
    echo -e "${RED}✗ 仍有 $REMAINING_WRONG 个配置未修复${NC}"
fi

echo ""
echo "=========================================="
echo "修复完成"
echo "=========================================="

