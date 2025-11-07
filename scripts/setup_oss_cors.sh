#!/bin/bash

# 阿里云 OSS CORS 配置脚本
# 使用 REST API 直接配置，不需要安装额外依赖

set -e

# 从环境变量读取配置
ACCESS_KEY_ID="${OSS_ACCESS_KEY_ID}"
ACCESS_KEY_SECRET="${OSS_ACCESS_KEY_SECRET}"
BUCKET_NAME="${OSS_BUCKET_NAME:-YOUR_BUCKET_NAME}"
ENDPOINT="${OSS_ENDPOINT:-oss-cn-beijing.aliyuncs.com}"

if [ -z "$ACCESS_KEY_ID" ] || [ -z "$ACCESS_KEY_SECRET" ]; then
    echo "❌ 错误：请设置环境变量 OSS_ACCESS_KEY_ID 和 OSS_ACCESS_KEY_SECRET"
    exit 1
fi

echo "正在为 Bucket '$BUCKET_NAME' 配置 CORS 规则..."
echo ""

# CORS 配置 XML
CORS_CONFIG='<?xml version="1.0" encoding="UTF-8"?>
<CORSConfiguration>
  <CORSRule>
    <AllowedOrigin>*</AllowedOrigin>
    <AllowedMethod>GET</AllowedMethod>
    <AllowedMethod>HEAD</AllowedMethod>
    <AllowedHeader>*</AllowedHeader>
    <ExposeHeader>ETag</ExposeHeader>
    <ExposeHeader>x-oss-request-id</ExposeHeader>
    <MaxAgeSeconds>3600</MaxAgeSeconds>
  </CORSRule>
</CORSConfiguration>'

# 构建请求
DATE=$(env TZ=GMT date "+%a, %d %b %Y %H:%M:%S GMT")
CONTENT_TYPE="application/xml"
RESOURCE="/${BUCKET_NAME}/?cors"

# 计算签名
STRING_TO_SIGN="PUT\n\n${CONTENT_TYPE}\n${DATE}\n${RESOURCE}"
SIGNATURE=$(echo -en "$STRING_TO_SIGN" | openssl sha1 -hmac "$ACCESS_KEY_SECRET" -binary | base64)

# 发送 PUT 请求
echo "发送 CORS 配置请求..."
HTTP_CODE=$(curl -s -w "%{http_code}" -o /tmp/cors_response.txt \
  -X PUT \
  -H "Host: ${BUCKET_NAME}.${ENDPOINT}" \
  -H "Date: ${DATE}" \
  -H "Content-Type: ${CONTENT_TYPE}" \
  -H "Authorization: OSS ${ACCESS_KEY_ID}:${SIGNATURE}" \
  -d "$CORS_CONFIG" \
  "https://${BUCKET_NAME}.${ENDPOINT}/?cors")

echo ""
if [ "$HTTP_CODE" == "200" ]; then
    echo "✅ CORS 配置成功！"
    echo ""
    echo "配置详情："
    echo "  - 允许的来源: * (所有域名)"
    echo "  - 允许的方法: GET, HEAD"
    echo "  - 允许的请求头: * (所有)"
    echo "  - 暴露的响应头: ETag, x-oss-request-id"
    echo "  - 缓存时间: 3600 秒"
    echo ""
    echo "现在返回 Label Studio 刷新页面（Ctrl+Shift+R），图片应该能正常显示了！"
else
    echo "❌ CORS 配置失败，HTTP 状态码: $HTTP_CODE"
    echo ""
    echo "响应内容："
    cat /tmp/cors_response.txt
    echo ""
    echo ""
    echo "请按照以下指南手动配置："
    echo "1. 访问 https://oss.console.aliyun.com/"
    echo "2. 选择 bucket: $BUCKET_NAME"
    echo "3. 进入 权限管理 → 跨域设置（CORS）"
    echo "4. 参考 /home/ecs-user/OSS_CORS_配置指南.md 进行配置"
    exit 1
fi

# 验证配置
echo ""
echo "验证 CORS 配置..."
HTTP_CODE=$(curl -s -w "%{http_code}" -o /tmp/cors_check.txt \
  -X OPTIONS \
  -H "Origin: http://YOUR_SERVER_IP:8080" \
  -H "Access-Control-Request-Method: GET" \
  -v \
  "https://${BUCKET_NAME}.${ENDPOINT}/" 2>&1)

if echo "$HTTP_CODE" | grep -q "Access-Control-Allow-Origin"; then
    echo "✅ CORS 验证成功！"
else
    echo "⚠️  CORS 可能需要几秒钟生效，请稍后刷新 Label Studio"
fi

rm -f /tmp/cors_response.txt /tmp/cors_check.txt

