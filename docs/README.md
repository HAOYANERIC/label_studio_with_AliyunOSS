# Label Studio OSS 集成文档

欢迎查阅 Label Studio 与阿里云 OSS 集成的完整文档！

---

## 📚 文档列表

### 🌟 [文档索引](./文档索引.md)
完整的文档导航和使用指南，推荐首先阅读。

### 📖 [OSS集成完整指南](./OSS集成完整指南.md)
最全面的集成文档，包含所有问题的解决方案和技术细节。

### 🔒 [OSS_CORS配置指南](./OSS_CORS配置指南.md)
专门讲解如何配置阿里云 OSS 的 CORS 规则，解决图片无法显示的问题。

### ⚡ [快速参考](./快速参考.md)
配置参数和命令的速查手册，适合日常运维使用。

### 🔧 [图片导入问题排查](./TROUBLESHOOTING_JPG_IMPORT.md)
专门解决 JPG/PNG 等图片文件无法导入的问题（错误提示：文件不是 JSON/JSONL/Parquet）。

---

## 🎯 快速导航

### 我是新用户，第一次配置

1. 阅读 → [文档索引](./文档索引.md)
2. 跟随 → [OSS集成完整指南](./OSS集成完整指南.md)
3. 配置 → [OSS_CORS配置指南](./OSS_CORS配置指南.md)

### 我遇到了问题

1. 快速定位 → [快速参考](./快速参考.md) - 故障排查章节
2. 深入了解 → [OSS集成完整指南](./OSS集成完整指南.md) - 对应问题章节

### 我需要日常运维

1. 使用 → [快速参考](./快速参考.md)
2. 运行 → `../scripts/verify_fix.sh`

---

## 🔍 常见问题速查

| 问题症状 | 查看文档 | 章节 |
|---------|---------|------|
| Test Connection 失败 (403) | OSS集成完整指南 | 问题 1 |
| 图片无法显示（CORS） | OSS_CORS配置指南 | 全部 |
| 域名验证错误 | OSS集成完整指南 | 问题 2 |
| 文件格式不支持 | OSS集成完整指南 | 问题 3 |
| JPG/PNG 无法导入 | 图片导入问题排查 | 全部 |
| 需要命令速查 | 快速参考 | 全部 |

---

## 🛠️ 相关脚本

所有脚本位于 `../scripts/` 目录：

- `patch_label_studio.sh` - 修补虚拟托管样式支持
- `fix_aliyuncs_domain.sh` - 修复域名验证问题  
- `setup_oss_cors.sh` - 自动配置 OSS CORS
- `fix_storage_use_blob_urls.sh` - 修复图片导入配置问题
- `test_with_virtual_host.py` - 测试 OSS 连接
- `diagnose_oss_permissions.py` - 诊断权限问题
- `verify_fix.sh` - 验证修补是否生效

---

## 📞 获取帮助

1. 先查看文档索引了解文档结构
2. 根据问题查找对应的文档章节
3. 运行诊断脚本定位问题
4. 查看 Docker 日志了解详细错误

```bash
# 查看日志
sudo docker logs label-studio-app --tail 100

# 运行诊断
cd ../scripts
python3 diagnose_oss_permissions.py
```

---

**维护**: DevOps Team  
**更新**: 2025-11-06  
**版本**: 1.0

