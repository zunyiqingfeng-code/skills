# 论文工作流Agent系统

基于Word COM接口的学术论文自动化工作流系统，支持模板生成、格式规范化、质量检查、批量处理等功能。

## 功能特性

✅ **模板生成**：基于现有论文模板快速生成新论文
✅ **格式规范化**：自动应用学校格式规范（字体、字号、行距、页边距）
✅ **智能内容填充**：支持结构化内容填充和占位符替换
✅ **质量检查**：自动验证格式合规性和内容完整性
✅ **批量处理**：支持多文档批量格式化和检查
✅ **可点击目录**：自动生成支持Ctrl+点击跳转的目录
✅ **格式规范配置**：支持多学校格式规范，可扩展配置

## 快速开始

### 安装依赖
```bash
pip install pywin32 python-docx PyYAML
```

### 基本使用
```python
import sys
sys.path.insert(0, r"C:\Users\曾金昌\.claude\skills\thesis-workflow-agent\scripts")

from thesis_writer import create_thesis_from_dict

# 创建论文内容字典
content = {
    "title": "你的论文标题",
    "author": "你的姓名",
    "abstract_zh": "中文摘要内容...",
    "keywords_zh": ["关键词1", "关键词2"],
    # ... 更多内容
}

# 生成论文
result = create_thesis_from_dict(content, "我的论文.docx")
if result["success"]:
    print(f"✅ 论文已生成: {result['path']}")
```

## 项目结构

```
thesis-workflow-agent/
├── SKILL.md                 # 技能描述文件
├── setup.py                # 安装配置
├── scripts/                # 核心脚本
│   ├── word_connect.py     # Word COM连接
│   ├── thesis_writer.py    # 论文生成器主类
│   ├── format_manager.py   # 格式规范应用
│   ├── template_engine.py  # 模板解析与填充
│   ├── content_generator.py # 内容智能生成
│   ├── quality_checker.py  # 质量检查验证
│   └── cli_interface.py    # CLI命令行接口
├── references/             # 参考文档
├── examples/               # 使用示例
├── config/                 # 配置文件
│   ├── formats/            # 格式规范配置
│   └── templates/          # 论文模板文件
└── utils/                  # 工具函数
```

## 格式规范

系统支持多种学校格式规范，配置文件位于 `config/formats/`：

- `fujian_tech_college.json`：福建技术师范学院毕业论文格式规范
- 支持自定义格式规范，可扩展支持其他学校

## 模板系统

预置模板位于 `config/templates/`：

- `undergraduate_thesis_template.docx`：本科毕业论文模板
- 支持占位符替换和结构化内容填充

## 示例代码

查看 `examples/` 目录获取完整示例：

- `01_basic_thesis_generation.py`：基础论文生成
- `02_format_application.py`：格式规范化
- `03_content_generation.py`：智能内容填充
- `04_quality_check.py`：质量检查
- `05_batch_processing.py`：批量处理

## 许可证

MIT License