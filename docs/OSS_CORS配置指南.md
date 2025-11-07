# 阿里云 OSS CORS 配置指南

## 📋 问题原因

Label Studio 无法加载 OSS 图片是因为浏览器的跨域安全策略（CORS）阻止了请求。必须在 OSS 端配置 CORS 规则允许 Label Studio 访问。

---

## ✅ 通过阿里云控制台配置（推荐）

### 操作步骤

1. **登录阿里云 OSS 控制台**
   - 访问：https://oss.console.aliyun.com/
   - 登录你的阿里云账号

2. **选择你的 Bucket**
   - 找到并点击你的 bucket（如 `YOUR_BUCKET_NAME`）

3. **进入 CORS 配置**
   - 在左侧菜单找到：**权限管理** → **跨域设置（CORS）**
   - 或直接在顶部菜单找到 **跨域设置**

4. **创建 CORS 规则**
   - 点击 **创建规则** 或 **设置** 按钮
   - 填写以下配置：

   ```
   来源（Allowed Origins）：
   *
   
   允许的方法（Allowed Methods）：
   ☑ GET
   ☑ HEAD
   
   允许的 Headers（Allowed Headers）：
   *
   
   暴露的 Headers（Expose Headers）：
   ETag
   x-oss-request-id
   
   缓存时间（Max Age）：
   3600
   ```

5. **保存配置**
   - 点击 **确定** 保存
   - 返回 Label Studio，强制刷新页面（Ctrl+Shift+R）
   - 图片应该能正常显示了

---

## 📝 配置说明

- **来源（*）**：允许任何域名访问（生产环境建议改为具体的 Label Studio 域名）
- **GET/HEAD**：允许读取图片的 HTTP 方法
- **允许的 Headers（*）**：允许所有请求头
- **暴露的 Headers**：允许浏览器读取的响应头
- **缓存时间（3600）**：浏览器缓存 CORS 预检结果 1 小时

---

## 🔒 安全建议（生产环境）

配置完成后，如果要用于生产环境，建议：

1. **限制来源域名**：将 `AllowedOrigin` 从 `*` 改为具体的域名：
   ```
   http://your-labelstudio-domain.com
   https://your-labelstudio-domain.com
   ```

2. **确保 Bucket 权限正确**：
   - 私有读写：需要配置签名 URL（推荐）
   - 公共读：不需要签名，但不够安全

3. **启用 HTTPS**：确保所有访问都通过 HTTPS

4. **定期审计**：查看访问日志，发现异常访问

---

## 🔍 验证 CORS 配置

### 方法 1：浏览器控制台测试

```javascript
fetch('https://your-bucket.oss-cn-beijing.aliyuncs.com/test-image.jpg')
  .then(response => console.log('✅ CORS 配置成功', response))
  .catch(error => console.error('❌ CORS 仍然失败', error));
```

### 方法 2：命令行测试

```bash
curl -H "Origin: http://your-labelstudio-domain.com" \
     -H "Access-Control-Request-Method: GET" \
     -X OPTIONS \
     -v \
     https://your-bucket.oss-cn-beijing.aliyuncs.com/
```

如果返回包含 `Access-Control-Allow-Origin: *`，说明 CORS 配置成功。

---

## ❓ 常见问题

### Q1: 配置后还是看不到图片？

**解决方案**：
1. 清除浏览器缓存并强制刷新（Ctrl+Shift+R）
2. 检查 OSS bucket 的访问权限
3. 检查签名 URL 是否正确生成
4. 查看浏览器控制台的详细错误信息

### Q2: 为什么要配置 CORS？

**回答**：浏览器的同源策略（Same-Origin Policy）要求跨域请求必须得到目标服务器的明确允许。Label Studio 在浏览器中运行，而图片在 OSS 上，属于跨域请求。

### Q3: 配置生效需要多久？

**回答**：通常立即生效，最多等待 1-2 分钟。如果还不行，清除浏览器缓存重试。

### Q4: 可以针对特定文件夹配置 CORS 吗？

**回答**：CORS 是 bucket 级别的配置，无法针对特定文件夹。但可以在配置中指定特定的路径前缀。

---

## 📖 相关资源

- [阿里云 OSS CORS 官方文档](https://help.aliyun.com/document_detail/31870.html)
- [浏览器 CORS 机制详解](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/CORS)
- [Label Studio 云存储配置](https://labelstud.io/guide/storage.html)

---

**文档版本**: 1.0  
**最后更新**: 2025-11-06

