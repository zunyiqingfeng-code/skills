# MarkItDown转换技能

基于Microsoft MarkItDown项目的OpenCode技能，提供强大的文档转换功能。

## 功能特性

- **多格式支持**: PDF、Word、Excel、PowerPoint、图片、音频、HTML、文本等
- **高质量转换**: 保留文档结构、表格、列表、链接等Markdown元素
- **高级功能**: OCR图像识别、Azure Document Intelligence、LLM图像描述
- **批量处理**: 支持文件夹批量转换和ZIP文件处理
- **插件系统**: 支持第三方插件扩展功能

## 安装依赖

### 基本安装
```bash
# 安装所有依赖（推荐）
pip install 'markitdown[all]'
```

### 按需安装
```bash
# 仅安装基本功能
pip install markitdown

# 按格式安装
pip install 'markitdown[pdf]'       # PDF支持
pip install 'markitdown[docx]'      # Word支持
pip install 'markitdown[pptx]'      # PowerPoint支持
pip install 'markitdown[xlsx]'      # Excel支持

# 高级功能
pip install markitdown-ocr          # OCR插件
pip install openai                  # LLM图像描述
```

### 使用安装脚本
```bash
python install_dependencies.py
```

## 快速开始

### 基本使用
```python
import sys
sys.path.insert(0, "技能目录路径/scripts")
from markitdown_wrapper import convert_file

# 转换单个文件
result = convert_file("document.pdf", output_path="document.md")

if result["success"]:
    print(f"转换成功! 输出文件: {result['output_file']}")
else:
    print(f"转换失败: {result['error']}")
```

### 批量转换
```python
from markitdown_wrapper import batch_convert

result = batch_convert(
    "input_folder/",
    "output_folder/",
    recursive=True,
    file_patterns=["*.pdf", "*.docx", "*.xlsx"]
)

print(f"批量转换完成: {result['successful']}成功, {result['failed']}失败")
```

### 高级功能
```python
from markitdown_wrapper import convert_with_ocr
from openai import OpenAI

# 使用OCR转换图片
client = OpenAI()
result = convert_with_ocr(
    "scanned_document.jpg",
    llm_client=client,
    llm_model="gpt-4o",
    output_path="extracted_text.md"
)
```

## 目录结构

```
markitdown-converter/
├── SKILL.md                    # 技能描述文件
├── README.md                   # 本文档
├── requirements.txt            # 依赖列表
├── install_dependencies.py     # 依赖安装脚本
├── scripts/                    # 技能脚本
│   ├── __init__.py
│   ├── markitdown_wrapper.py   # 核心包装器
│   └── tool_registry.py        # 工具注册
├── examples/                   # 使用示例
│   ├── basic_conversion.py
│   └── advanced_options.py
├── config/                     # 配置文件目录
└── repo/                       # MarkItDown完整仓库
    └── packages/markitdown/    # MarkItDown源代码
```

## 示例

运行示例代码查看详细用法：

```bash
# 基本转换示例
python examples/basic_conversion.py

# 高级功能示例
python examples/advanced_options.py

# 导入测试
python test_import.py
```

## 在OpenCode中使用

当在OpenCode对话中提到以下关键词时，技能会自动触发：

- markdown转换工具
- 文件转markdown工具  
- markitdown
- 文档转换
- 文件转换
- PDF转markdown
- Word转markdown
- Excel转markdown
- PPT转markdown
- 图片转markdown
- 批量转换
- OCR识别

### 示例对话

```
用户: 帮我把这个PDF文件转换成Markdown格式
AI: 我可以使用MarkItDown转换技能帮您转换PDF文件。请提供文件路径。

用户: 我有这个文档需要转换: C:\Documents\report.pdf
AI: 正在转换文件...
    转换成功! 已将结果保存为 report.md
```

## 支持的文件格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| PDF文档 | .pdf | 支持文字提取和OCR |
| Word文档 | .docx | 保留样式和结构 |
| Excel表格 | .xlsx, .xls | 表格数据转换 |
| PowerPoint | .pptx | 幻灯片内容提取 |
| 图片文件 | .jpg, .png, .gif, .bmp | OCR文字识别 |
| 音频文件 | .mp3, .wav | 语音转文字 |
| 文本文件 | .txt, .csv, .json, .xml | 直接转换 |
| HTML网页 | .html | 网页内容提取 |
| ZIP压缩包 | .zip | 批量处理内部文件 |
| YouTube视频 | URL | 字幕提取 |

## 故障排除

### 常见问题

1. **导入错误: No module named 'magika'**
   ```
   运行: pip install 'markitdown[all]'
   ```

2. **OCR功能不可用**
   ```
   安装OCR插件: pip install markitdown-ocr
   安装OpenAI库: pip install openai
   ```

3. **Azure功能不可用**
   ```
   安装Azure依赖: pip install 'markitdown[az-doc-intel]'
   配置Azure终结点和API密钥
   ```

4. **文件转换失败**
   - 检查文件路径是否正确
   - 确认文件格式受支持
   - 检查文件是否损坏或被加密

### 获取帮助

运行诊断脚本:
```bash
python test_import.py
```

查看技能信息:
```python
from scripts.tool_registry import markitdown_get_info
print(markitdown_get_info())
```

## 参考链接

- [MarkItDown GitHub仓库](https://github.com/microsoft/markitdown)
- [MarkItDown官方文档](https://github.com/microsoft/markitdown#readme)
- [OpenCode技能系统](https://opencode.ai)

## 许可证

本项目基于MIT许可证，包含的MarkItDown项目同样使用MIT许可证。

技能由OpenCode社区维护，基于Microsoft MarkItDown项目构建。