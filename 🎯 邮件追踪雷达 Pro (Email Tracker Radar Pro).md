# 🎯 邮件追踪雷达 Pro (Email Tracker Radar Pro)

这是一个专为 macOS 设计的轻量级、极客风**邮件阅读状态追踪工具**。它巧妙地将 Flask 后端引擎与 Tkinter 桌面雷达界面合二为一，通过 macOS 底层的 AppleScript (`osascript`) 将追踪探针以**富文本**形式强行注入系统剪贴板，让你在使用 Web 版邮箱（如 Gmail、QQ、网易）时，只需一个 `Cmd+V` 即可实现无感追踪。

## ✨ 核心特性与技术亮点

- **一体化架构 (All-in-One)**：彻底告别终端启动后端的繁琐。双击运行即可在后台守护线程中启动 Flask 服务器，前台展示无缝整合的实时雷达监控面板。
- **系统级剪贴板注入**：利用 `osascript` 绕过普通 Python 库无法复制富文本的限制，确保带有隐形 `<img>` 标签的 HTML 完美兼容网页版邮件编辑器的粘贴操作。
- **防阉割路径伪装术 (Path Variable Steganography)**：
  - **痛点**：现代网页邮箱编辑器（XSS 过滤器）会强行删除图片 URL 中的 `?uid=xxx` 查询参数，导致追踪失效。
  - **方案**：采用高级的 Base64 URL 路径编码（例：`/t/VklQX0hS/171800000/px.gif`），将目标标识伪装成静态目录结构，完美骗过所有网页端过滤机制。
- **15秒创世免疫期 (Anti-Preload)**：智能识别并拦截由于 macOS 剪贴板预加载、草稿箱二次渲染导致的“假访问”日志，确保雷达只在真正的收件人打开时才会报警。

## 🚀 快速开始

### 1. 环境准备

本项目专为 **macOS** 打造。请确保你已安装 Python 3，并安装了依赖：

```
pip install flask
```

### 2. 准备内网穿透

由于邮件追踪需要一个公网地址，建议使用免费的 Cloudflare Tunnel：

```
# 安装 cloudflared (如果未安装)
brew install cloudflare/cloudflare/cloudflared

# 启动针对 5001 端口的穿透
cloudflared tunnel --url http://localhost:5001 --protocol http2
```

获取终端输出的类似于 `https://xxx-xxx.trycloudflare.com` 的公网链接。

### 3. 运行与使用

1. 启动程序：

   ```
   python tracker_radar_pro_v4.py
   ```

2. 在弹出的 GUI 界面中，填入你的 **外网域名** 和 **目标标识 (Sign)**。

3. 点击 **“🪄 一键生成并写入 Mac 剪贴板”**。

4. 打开任意网页版邮箱（如 Gmail），新建邮件，在正文中按下 `Cmd + V` 粘贴。

5. 正常编辑邮件并发送。

6. 保持雷达程序运行，静候佳音！当目标打开邮件时，雷达面板会立即弹出绿色高亮提示。

## ⚠️ 免责声明

本项目仅供学习网络协议、Flask 路由机制及防反爬策略测试使用。请遵守当地法律法规，勿将其用于任何侵犯他人隐私或发送垃圾邮件的非法活动。