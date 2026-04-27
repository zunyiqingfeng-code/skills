# markitdown-converter技能脚本包
"""
MarkItDown转换技能 - 基于Microsoft MarkItDown的文档转换系统

提供文件转Markdown功能，支持PDF、Word、Excel、PPT、图片、音频等多种格式。
"""

__version__ = "1.0.0"
__author__ = "OpenCode Skills"
__description__ = "MarkItDown文档转换技能"

# 导出主要功能
from .markitdown_wrapper import (
    convert_file,
    convert_to_markdown,
    batch_convert,
    convert_with_ocr,
    convert_with_azure,
    list_plugins,
    MarkItDownWrapper,
    BatchProcessor
)

# 工具注册
from .tool_registry import (
    markitdown_convert_file,
    markitdown_batch_convert,
    markitdown_convert_with_options,
    markitdown_list_plugins
)

__all__ = [
    # 核心功能
    "convert_file",
    "convert_to_markdown", 
    "batch_convert",
    "convert_with_ocr",
    "convert_with_azure",
    "list_plugins",
    "MarkItDownWrapper",
    "BatchProcessor",
    
    # 工具函数
    "markitdown_convert_file",
    "markitdown_batch_convert",
    "markitdown_convert_with_options",
    "markitdown_list_plugins"
]