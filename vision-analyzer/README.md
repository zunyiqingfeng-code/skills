# 视觉分析技能 (Vision Analyzer)

基于 Qwen-VL 的自动图片分析系统，为 OpenCode 提供强大的视觉能力。

## 功能特性

✅ **自动触发** - 检测图片路径、URL和关键词时自动分析  
✅ **多语言支持** - 中文、英文、日文、韩文、法文、西班牙文、德文  
✅ **综合分析** - 对象识别、场景理解、文本提取、颜色分析、布局分析  
✅ **详细程度控制** - 简要、普通、详细、全面四种分析级别  
✅ **智能缓存** - 结果缓存1小时，提高性能  
✅ **错误处理** - 友好的错误提示和解决方案  

## 快速开始

### 1. 安装依赖
```bash
pip install openai httpx pillow
```

### 2. 配置技能
确保技能目录位于：
```
C:\Users\曾金昌\.claude\skills\vision-analyzer\
```

### 3. 验证安装
运行测试脚本：
```bash
cd "C:\Users\曾金昌\.claude\skills\vision-analyzer\scripts"
python example_integration.py
```

## 使用方法

### 自动模式（推荐）
在对话中提及图片，系统会自动分析：

```
用户：帮我看看这个截图 C:\Users\曾金昌\Pictures\Screenshots\test.png
AI： [自动分析图片并提供详细描述]
```

### 手动调用
直接请求图片分析：

```
用户：请分析这张图片
用户：描述一下这个截图的内容
用户：这是什么图片？
用户：分析图片：https://example.com/image.jpg
```

### 多语言支持
指定分析语言：

```
用户：用英文分析这张图片
用户：Describe this image in English
用户：この画像を分析してください
```

### 详细程度控制
指定分析详细程度：

```
用户：简要描述这张图片
用户：详细分析这个图表
用户：全面分析这张照片的内容
```

## 技能配置

### 触发关键词
技能会在以下情况自动触发：
- 文件路径包含图片扩展名 (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.bmp`)
- URL包含图片链接
- 消息中包含图片相关关键词
- 用户明确请求图片分析

### API配置
技能使用 DashScope 国际区的 Qwen-VL-Plus 模型：
- API密钥：已在 `vision_helper.py` 中配置
- 基础URL：`https://dashscope.aliyuncs.com/compatible-mode/v1`
- 模型：`qwen-vl-plus`

如需修改配置，编辑 `scripts/vision_helper.py` 中的常量。

## 文件结构

```
vision-analyzer/
├── SKILL.md                    # 技能描述和配置
├── README.md                   # 本文档
└── scripts/
    ├── vision_helper.py        # 核心视觉功能
    ├── vision_processor.py     # 自动检测处理器
    ├── example_integration.py  # 集成示例
    └── __init__.py            # 包初始化
```

## 核心模块

### vision_helper.py
提供基础视觉分析功能：
- `analyze_image()` - 主分析函数
- `analyze_image_zh()` - 中文分析便捷函数
- `analyze_image_en()` - 英文分析便捷函数
- `tool_view_image()` - 向后兼容函数
- `get_stats()` - 获取统计信息
- `test_connection()` - 测试API连接

### vision_processor.py
提供自动检测和处理功能：
- `VisionProcessor` - 自动检测图片引用
- `get_vision_processor()` - 获取处理器单例
- 支持文件路径、URL和关键词检测
- 多语言和详细程度自动推断

## 集成到OpenCode

技能会自动被 OpenCode 检测和加载。当技能触发时：

1. **检测阶段** - 分析用户消息中的图片引用
2. **分析阶段** - 调用 Qwen-VL API 分析图片
3. **格式化阶段** - 根据语言和详细程度格式化结果
4. **输出阶段** - 将分析结果包含在回复中

## 性能优化

### 缓存系统
- 相同图片的相同分析结果缓存1小时
- 基于文件哈希或URL生成缓存键
- 自动清理过期缓存

### 图片预处理
- 自动调整过大图片尺寸（最大2048像素）
- 优化图片编码格式（转换为JPEG）
- 文件大小检查（最大10MB）

### 错误处理
- 文件不存在或无法访问
- 不支持的图片格式
- 网络连接问题
- API调用失败

所有错误都会提供友好的中文提示和解决方案建议。

## 示例输出

```
[视觉分析结果] (耗时2.3秒 | 详细程度: 详细)
------------------------------------------------------------
这张图片显示了一个代码编辑器的界面。界面分为左右两个部分：

左侧是文件浏览器，显示项目目录结构，包含"src"、"tests"、"docs"等文件夹。
右侧是代码编辑区域，显示Python代码，内容是关于数据处理函数的定义。

界面使用深色主题，语法高亮显示关键字、字符串和注释。顶部有菜单栏，
包含"File"、"Edit"、"View"等选项。底部状态栏显示当前行号、列号和编码信息。

整体是典型的IDE（集成开发环境）界面，布局专业整洁。
------------------------------------------------------------
```

## 故障排除

### 常见问题

1. **导入错误**：确保已安装所有依赖
   ```bash
   pip install openai httpx pillow
   ```

2. **API连接失败**：检查API密钥和网络连接

3. **图片处理失败**：确保图片格式受支持，文件大小不超过10MB

4. **技能未触发**：检查触发关键词是否正确，或手动请求分析

### 调试信息
运行以下命令获取调试信息：
```bash
cd "C:\Users\曾金昌\.claude\skills\vision-analyzer\scripts"
python -c "from vision_helper import test_connection; print(test_connection())"
```

## 扩展开发

### 添加新语言
在 `vision_helper.py` 的 `_build_question()` 函数中添加语言支持。

### 修改触发规则
编辑 `SKILL.md` 中的 `trigger-keywords` 或修改 `vision_processor.py` 中的检测逻辑。

### 自定义分析问题
修改 `vision_processor.py` 中的问题提取逻辑，支持更多自定义问题类型。

## 许可证

本项目基于已有的 ds.py 视觉功能开发，遵循原代码的许可条款。

## 更新日志

### v1.0.0 (2026-04-10)
- 初始版本发布
- 基于 Qwen-VL 的视觉分析
- 自动检测和触发系统
- 多语言和详细程度支持
- 完整的错误处理和缓存系统