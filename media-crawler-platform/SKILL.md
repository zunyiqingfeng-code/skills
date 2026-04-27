---
description: "Media crawling platform for Bilibili video scraping/downloading, Xiaohongshu data extraction, Pexels API integration, and general web scraping with proxy support and anti-detection. Use when user mentions web scraping, crawling, Bilibili, Xiaohongshu, Pexels, yt-dlp, ffmpeg, video download, media scraping, 爬虫, 数据抓取, B站下载, 小红书爬取, 媒体数据, 视频下载, 网页爬取."
---

# 媒体爬虫平台技能

## 项目概述
- **项目路径**: `C:\Users\曾金昌\Desktop\bilibili_hot_videos`
- **启动方式**: `python app.py`，访问 http://localhost:7788
- **架构**: 单文件Python HTTP服务器 + 单页HTML前端

## 服务器部署配置

### 阿里云ECS服务器信息
| 项目 | 值 |
|------|------|
| 公网 IP | 47.83.122.180 |
| 内网 IP | 172.26.225.193 |
| 地区 | 中国香港 C |
| 操作系统 | Ubuntu 20.04.6 LTS |
| 配置 | 2 核 vCPU / 2 GiB 内存 |
| 带宽 | 100 Mbps（峰值） |
| 登录用户 | root |
| 认证方式 | SSH 密钥对 `yl` |
| 密钥文件 | `G:\浏览器下载\yl.pem` |

### SSH连接命令
```bash
ssh -i "G:/浏览器下载/yl.pem" -o StrictHostKeyChecking=no root@47.83.122.180
```

### 服务器管理命令
```bash
# 长时间任务使用tmux
tmux new -s work
tmux attach -t work

# 服务管理（以STONE项目为例）
systemctl status stone        # 查看服务
systemctl restart stone       # 重启服务
journalctl -u stone -n 50     # 查日志
fuser -k 8001/tcp             # 清理端口占用
/www/server/nginx/sbin/nginx -s reload  # 重载nginx
```

### 注意事项
1. 密钥文件`yl.pem`只能下载一次，需妥善保管
2. 试用额度有效期至2026-06-04，注意监控用量
3. 开放端口需在阿里云控制台-安全组配置入方向规则

## 核心功能模块

### 1. B站热门视频爬取
- API: `https://api.bilibili.com/x/web-interface/popular?ps=20&pn=N`
- 爬取3页（60条）取前50，无需Cookie
- 数据缓存: `videos.csv`
- 前端展示: 播放量柱状图、播放vs弹幕散点图

### 2. B站视频下载（音视频分离合并）
- Bilibili使用DASH格式：视频(.m4s) + 音频(.m4a)分离
- 使用yt-dlp Python API自动下载合并
- 关键配置:
```python
ydl_opts = {
    "outtmpl": "downloads/%(title)s [%(id)s].%(ext)s",
    "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best",
    "merge_output_format": "mp4",
    "progress_hooks": [hook],
}
```
- 需要ffmpeg进行音视频合并

### 3. 小红书爬取
- 反爬机制: 需要`x-s`签名（JS计算）
- 解决方案: 使用undetected-chromedriver无头Chrome
- Cookie获取: 登录后从Network面板复制Cookie

### 4. Pexels API
- 免费公开API，需要注册获取API Key
- 图片搜索: `https://api.pexels.com/v1/search`
- 视频搜索: `https://api.pexels.com/videos/search`

### 5. 通用URL爬取
- 纯urllib + 正则，无BeautifulSoup依赖
- 支持标题、OG图片、链接、图片、正文提取

## 前端设计
- 多标签页切换
- 下载队列浮层（右下角固定）
- 实时进度轮询（每2秒）

## 依赖包
```
yt-dlp                    # B站下载+音视频合并
selenium                  # 小红书自动化
undetected-chromedriver   # 无头Chrome驱动
requests                  # （可选）
ffmpeg                    # 音视频合并必须
```

## 注意事项
1. Bilibili下载必须有ffmpeg才能合并音视频
2. 小红书爬取依赖Chrome浏览器，首次约15-30秒
3. Pexels需要API Key
4. 代理可能导致localhost请求502
5. 下载文件保存在`downloads/`目录

---

# OpenCode配置知识

## 配置文件位置
- `C:\Users\曾金昌\.config\opencode\opencode.json`
- 记忆目录: `C:\Users\曾金昌\.opencode_memory\`

## 核心功能

### 1. 自动记忆系统
- 新会话自动读取用户档案、项目状态、行为规范
- 记忆文件: `.opencode_memory\`目录，纯Markdown格式
- 智能存储触发条件:
  - 用户纠正做法 → feedback类型
  - 项目里程碑变化 → project类型  
  - 学到新偏好/背景 → user类型
  - 发现位置信息 → reference类型

### 2. MCP工具配置
| MCP | 用途 | 状态 |
|-----|------|------|
| matlab | MATLAB代码执行/Simulink建模 | 默认开启 |
| cad-mcp | CAD自动化操作 | 默认开启 |
| vision-analyzer | 图片/截图分析 | 默认开启 |
| solidworks | SolidWorks自动化 | 默认关闭 |

### 3. 支持模型
- 默认: DeepSeek Chat (deepseek/deepseek-chat)
- 可切换: 阿里云百炼Qwen系列

## 限制与注意事项

### 记忆限制
- 跨会话记忆依赖文件读取，不是模型原生能力
- 记忆文件不会自动备份
- 不要存储API密钥等敏感信息

### MCP限制
- MATLAB MCP需要本机安装MATLAB
- vision-analyzer和cad-mcp依赖Python脚本正常运行
- MCP工具每次会话重新连接

### 配置变更
- 修改`opencode.json`后必须关闭当前会话、新开会话才生效
- `instructions`字段只在新建会话时注入

## 快速排查
| 症状 | 原因 | 解决 |
|------|------|------|
| DeepSeek说没有记忆 | 会话在改配置前开的 | 关掉重新开一个会话 |
| MCP显示Disabled | enabled:false或脚本路径错误 | 检查opencode.json + 脚本是否存在 |
| 记忆没有自动保存 | save_memory.py报错/模型未触发 | 手动运行list命令检查 |
| MATLAB MCP连不上 | MATLAB未启动或路径错误 | 先手动打开MATLAB，再重启OpenCode会话 |

## 手动操作命令
```bash
# 查看记忆列表
D:\tool\py\python.exe C:\Users\曾金昌\.opencode_memory\save_memory.py list

# 保存项目记忆
D:\tool\py\python.exe C:\Users\曾金昌\.opencode_memory\save_memory.py project "名称" "内容" "描述"
```

---

## 触发场景
- 用户提到媒体爬虫、视频下载、B站爬虫、小红书爬取、Pexels API
- 用户需要配置OpenCode、MCP工具、记忆系统
- 用户遇到OpenCode相关问题需要排查
- 用户需要连接阿里云服务器、部署应用、管理服务器服务

## 触发关键词
媒体爬虫、B站下载、小红书爬取、Pexels、yt-dlp、ffmpeg、OpenCode配置、MCP工具、记忆系统、MATLAB自动化、CAD自动化、阿里云服务器、服务器部署、SSH连接、tmux、系统服务管理