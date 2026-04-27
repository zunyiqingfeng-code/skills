# CAD-MCP Skill for Opencode

基于 [CAD-MCP](https://github.com/daobataotie/CAD-MCP) 项目的 opencode 技能，提供 2D CAD 自动化功能。

## 功能特性

- **支持多种 2D CAD 软件**: AutoCAD、浩辰CAD、中望CAD
- **自然语言绘图**: 通过自然语言指令控制 CAD 绘图
- **完整绘图功能**: 直线、圆、圆弧、矩形、多段线、文本、标注等
- **图层管理**: 创建和切换图层
- **文件保存**: 保存为 DWG 格式

## 安装方法

### 方法一：使用安装脚本

```bash
cd "C:\Users\曾金昌\.claude\skills\cad-mcp"
node install.js
```

### 方法二：手动安装

1. 确保已安装 Python 依赖：
   ```bash
   pip install pywin32>=228 mcp>=0.1.0 pydantic>=2.0.0
   ```

2. 复制技能到目标目录：
   ```bash
   # 复制到 Claude skills 目录
   xcopy /E "C:\Users\曾金昌\.claude\skills\cad-mcp" "%USERPROFILE%\.claude\skills\cad-mcp\"
   ```

## 使用方法

### 作为 MCP 服务器运行

```bash
python "C:\Users\曾金昌\.claude\skills\cad-mcp\src\server.py"
```

### 在 Claude Desktop 中配置

将以下配置添加到 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "CAD-MCP": {
      "command": "python",
      "args": [
        "C:\\Users\\曾金昌\\.claude\\skills\\cad-mcp\\src\\server.py"
      ]
    }
  }
}
```

### 在 Opencode 中使用

当用户提到以下关键词时，opencode 会自动调用此技能：
- AutoCAD、CAD、工程图、制图、绘图
- 浩辰CAD、中望CAD、DWG
- 图层、标注、尺寸标注

## 自然语言指令示例

```
"画一个红色的圆，半径为 50，圆心在 (100,100)"
"画一个 200x150 的矩形，填充蓝色"
"添加文字 '设计说明' 到 (50,50)"
"保存当前图纸为 'my_drawing.dwg'"
"画一条从 (0,0) 到 (100,100) 的线"
```

## API 功能

| 功能 | API 名称 | 参数 |
|------|----------|------|
| 绘制直线 | `draw_line` | start_point, end_point, layer, color |
| 绘制圆形 | `draw_circle` | center, radius, layer, color |
| 绘制圆弧 | `draw_arc` | center, radius, start_angle, end_angle, layer, color |
| 绘制矩形 | `draw_rectangle` | corner1, corner2, layer, color |
| 绘制多段线 | `draw_polyline` | points, layer, color |
| 添加文本 | `draw_text` | position, text, height, layer, color |
| 添加标注 | `add_dimension` | start_point, end_point, text_position, textheight, layer, color |
| 绘制填充 | `draw_hatch` | boundary_points, pattern, layer, color |
| 保存图纸 | `save_drawing` | filename |
| 处理自然语言命令 | `process_command` | command |

## 配置文件

编辑 `src/config.json` 以配置 CAD 软件和服务器设置：

```json
{
  "server": {
    "name": "CAD MCP 服务器",
    "version": "1.0.0"
  },
  "cad": {
    "type": "AUTOCAD",
    "startup_wait_time": 20,
    "command_delay": 0.5
  },
  "output": {
    "directory": "./output",
    "default_filename": "cad_drawing.dwg"
  }
}
```

## 故障排除

1. **无法连接 CAD 软件**:
   - 确保 CAD 软件已安装并运行
   - 检查 COM 接口权限
   - 确认 `cad.type` 配置正确

2. **命令执行失败**:
   - 增加 `command_delay` 设置
   - 检查日志文件 `cad_mcp.log`

3. **依赖安装问题**:
   - 确保使用正确的 Python 版本 (3.8+)
   - 使用虚拟环境避免版本冲突

## 项目结构

```
cad-mcp/
├── src/
│   ├── __init__.py
│   ├── cad_controller.py    # CAD 控制器
│   ├── nlp_processor.py     # 自然语言处理器
│   ├── server.py            # MCP 服务器
│   └── config.json          # 配置文件
├── package.json             # npm 包配置
├── install.js               # 安装脚本
├── SKILL.md                 # 技能描述文件
├── README.md                # 本文档
└── requirements.txt         # Python 依赖
```

## 许可证

MIT License