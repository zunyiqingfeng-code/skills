#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
工具注册模块 - 为OpenCode提供MarkItDown转换工具
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional, List, Union
import json

# 添加技能脚本目录到路径
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

from scripts.markitdown_wrapper import (
    convert_file,
    batch_convert,
    convert_with_ocr,
    convert_with_azure,
    list_plugins,
    MarkItDownWrapper,
    BatchProcessor
)

def markitdown_convert_file(
    input_path: str,
    output_path: Optional[str] = None,
    enable_plugins: bool = False,
    llm_model: str = "gpt-4o",
    use_ocr: bool = False,
    docintel_endpoint: Optional[str] = None,
    docintel_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    转换单个文件为Markdown
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径（可选）
        enable_plugins: 是否启用插件系统
        llm_model: LLM模型名称（用于图像描述）
        use_ocr: 是否使用OCR功能
        docintel_endpoint: Azure Document Intelligence端点
        docintel_key: Azure Document Intelligence密钥
        
    Returns:
        Dict: 转换结果
    """
    try:
        # 检查文件是否存在
        input_path_obj = Path(input_path)
        if not input_path_obj.exists():
            return {
                "success": False,
                "error": f"文件不存在: {input_path}",
                "input_path": input_path
            }
        
        # 准备参数
        kwargs = {
            "enable_plugins": enable_plugins
        }
        
        # 添加Azure配置
        if docintel_endpoint and docintel_key:
            kwargs["docintel_endpoint"] = docintel_endpoint
            kwargs["docintel_key"] = docintel_key
        
        # 选择转换方法
        if use_ocr:
            # 需要LLM客户端进行OCR
            try:
                from openai import OpenAI
                llm_client = OpenAI()
                result = convert_with_ocr(
                    input_path,
                    llm_client=llm_client,
                    llm_model=llm_model,
                    output_path=output_path,
                    **kwargs
                )
            except ImportError:
                return {
                    "success": False,
                    "error": "使用OCR需要安装openai库: pip install openai",
                    "input_path": input_path
                }
        else:
            result = convert_file(input_path, output_path, **kwargs)
        
        # 格式化结果
        formatted_result = {
            "success": result.get("success", False),
            "input_file": input_path,
            "output_file": result.get("output_file"),
            "processing_time": result.get("processing_time", 0),
            "file_size": result.get("file_size"),
            "text_preview": result.get("text_content", "")[:500] + "..." 
            if result.get("text_content") and len(result.get("text_content", "")) > 500 
            else result.get("text_content", ""),
            "metadata": result.get("metadata", {}),
            "error": result.get("error") if not result.get("success") else None
        }
        
        return formatted_result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"转换过程中发生错误: {str(e)}",
            "input_path": input_path,
            "exception_type": type(e).__name__
        }

def markitdown_batch_convert(
    input_dir: str,
    output_dir: str,
    recursive: bool = True,
    file_patterns: List[str] = None,
    enable_plugins: bool = False
) -> Dict[str, Any]:
    """
    批量转换文件夹中的文件
    
    Args:
        input_dir: 输入目录路径
        output_dir: 输出目录路径
        recursive: 是否递归处理子目录
        file_patterns: 文件模式列表，如 ["*.pdf", "*.docx"]
        enable_plugins: 是否启用插件系统
        
    Returns:
        Dict: 批量处理结果
    """
    try:
        # 检查目录是否存在
        input_dir_obj = Path(input_dir)
        if not input_dir_obj.exists():
            return {
                "success": False,
                "error": f"输入目录不存在: {input_dir}",
                "input_dir": input_dir
            }
        
        # 设置默认文件模式
        if file_patterns is None:
            file_patterns = ["*.pdf", "*.docx", "*.xlsx", "*.pptx", "*.txt"]
        
        # 执行批量转换
        result = batch_convert(
            input_dir,
            output_dir,
            recursive=recursive,
            file_patterns=file_patterns,
            enable_plugins=enable_plugins
        )
        
        # 格式化结果
        formatted_result = {
            "success": True,
            "input_dir": input_dir,
            "output_dir": output_dir,
            "total_files": result.get("total_files", 0),
            "successful": result.get("successful", 0),
            "failed": result.get("failed", 0),
            "success_rate": result.get("success_rate", 0),
            "start_time": result.get("start_time"),
            "end_time": result.get("end_time"),
            "processed_files": [
                {
                    "input": f.get("input_type", ""),
                    "output": f.get("output_file", ""),
                    "success": f.get("success", False),
                    "processing_time": f.get("processing_time", 0)
                }
                for f in result.get("processed_files", [])
            ] if result.get("processed_files") else []
        }
        
        return formatted_result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"批量转换过程中发生错误: {str(e)}",
            "input_dir": input_dir,
            "output_dir": output_dir,
            "exception_type": type(e).__name__
        }

def markitdown_convert_with_options(
    input_path: str,
    output_path: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    使用高级选项转换文件
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径（可选）
        options: 高级选项字典，可包含：
            - enable_plugins: bool
            - llm_model: str
            - use_ocr: bool
            - docintel_endpoint: str
            - docintel_key: str
            - custom_prompt: str
            - timeout: int
            
    Returns:
        Dict: 转换结果
    """
    try:
        # 检查文件是否存在
        input_path_obj = Path(input_path)
        if not input_path_obj.exists():
            return {
                "success": False,
                "error": f"文件不存在: {input_path}",
                "input_path": input_path
            }
        
        # 准备参数
        options = options or {}
        kwargs = {
            "enable_plugins": options.get("enable_plugins", False)
        }
        
        # 添加其他选项
        for key in ["llm_model", "llm_prompt", "docintel_endpoint", "docintel_key"]:
            if key in options:
                kwargs[key] = options[key]
        
        # 创建包装器
        wrapper = MarkItDownWrapper(**kwargs)
        
        # 执行转换
        result = wrapper.convert(input_path, output_path)
        
        # 格式化结果
        formatted_result = {
            "success": result.get("success", False),
            "input_file": input_path,
            "output_file": result.get("output_file"),
            "processing_time": result.get("processing_time", 0),
            "text_preview": result.get("text_content", "")[:1000] + "..." 
            if result.get("text_content") and len(result.get("text_content", "")) > 1000 
            else result.get("text_content", ""),
            "options_used": options,
            "error": result.get("error") if not result.get("success") else None
        }
        
        return formatted_result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"高级转换过程中发生错误: {str(e)}",
            "input_path": input_path,
            "options": options,
            "exception_type": type(e).__name__
        }

def markitdown_list_plugins() -> Dict[str, Any]:
    """
    列出可用的MarkItDown插件
    
    Returns:
        Dict: 插件列表和状态
    """
    try:
        plugins = list_plugins()
        
        return {
            "success": True,
            "available_plugins": plugins,
            "plugin_count": len(plugins),
            "plugin_system_available": len(plugins) > 0
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"获取插件列表时发生错误: {str(e)}",
            "available_plugins": [],
            "plugin_count": 0,
            "exception_type": type(e).__name__
        }

def markitdown_get_info() -> Dict[str, Any]:
    """
    获取MarkItDown转换器信息
    
    Returns:
        Dict: 转换器信息和状态
    """
    try:
        # 检查markitdown是否可用
        from scripts.markitdown_wrapper import MARKITDOWN_AVAILABLE
        
        info = {
            "skill_name": "markitdown-converter",
            "skill_version": "1.0.0",
            "markitdown_available": MARKITDOWN_AVAILABLE,
            "supported_formats": [
                "PDF (.pdf)",
                "Word (.docx)",
                "Excel (.xlsx, .xls)",
                "PowerPoint (.pptx)",
                "Images (.jpg, .png, .gif, .bmp)",
                "Text (.txt, .csv, .json, .xml)",
                "HTML (.html)",
                "ZIP (.zip)",
                "Audio (.mp3, .wav)",
                "YouTube URLs"
            ],
            "advanced_features": [
                "OCR图像文字识别",
                "Azure Document Intelligence",
                "LLM图像描述",
                "插件系统",
                "批量处理"
            ]
        }
        
        # 尝试获取更多信息
        if MARKITDOWN_AVAILABLE:
            try:
                from markitdown import __version__ as markitdown_version
                info["markitdown_version"] = markitdown_version
            except:
                info["markitdown_version"] = "unknown"
        
        return info
        
    except Exception as e:
        return {
            "success": False,
            "error": f"获取信息时发生错误: {str(e)}",
            "skill_name": "markitdown-converter",
            "exception_type": type(e).__name__
        }

# ===== OpenCode兼容工具函数 =====

def markitdown_converter_convert_file(
    input_path: str,
    output_path: Optional[str] = None,
    enable_plugins: bool = False,
    llm_model: str = "gpt-4o",
    use_ocr: bool = False,
    docintel_endpoint: Optional[str] = None,
    docintel_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    OpenCode兼容工具: 转换单个文件为Markdown
    """
    return markitdown_convert_file(
        input_path, output_path, enable_plugins, 
        llm_model, use_ocr, docintel_endpoint, docintel_key
    )

def markitdown_converter_batch_convert(
    input_dir: str,
    output_dir: str,
    recursive: bool = True,
    file_patterns: List[str] = None,
    enable_plugins: bool = False
) -> Dict[str, Any]:
    """
    OpenCode兼容工具: 批量转换文件夹中的文件
    """
    return markitdown_batch_convert(
        input_dir, output_dir, recursive, file_patterns, enable_plugins
    )

def markitdown_converter_convert_with_options(
    input_path: str,
    output_path: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    OpenCode兼容工具: 使用高级选项转换文件
    """
    return markitdown_convert_with_options(input_path, output_path, options)

def markitdown_converter_list_plugins() -> Dict[str, Any]:
    """
    OpenCode兼容工具: 列出可用的MarkItDown插件
    """
    return markitdown_list_plugins()

def markitdown_converter_get_info() -> Dict[str, Any]:
    """
    OpenCode兼容工具: 获取MarkItDown转换器信息
    """
    return markitdown_get_info()

# ===== 工具导出 =====

__all__ = [
    # 原始工具函数
    "markitdown_convert_file",
    "markitdown_batch_convert",
    "markitdown_convert_with_options",
    "markitdown_list_plugins",
    "markitdown_get_info",
    
    # OpenCode兼容工具函数
    "markitdown_converter_convert_file",
    "markitdown_converter_batch_convert",
    "markitdown_converter_convert_with_options",
    "markitdown_converter_list_plugins",
    "markitdown_converter_get_info"
]

# ===== 测试函数 =====

def _test_tools():
    """测试工具函数"""
    print("测试MarkItDown工具函数...")
    
    # 测试获取信息
    info = markitdown_get_info()
    print(f"技能信息: {json.dumps(info, indent=2, ensure_ascii=False)}")
    
    # 测试插件列表
    plugins = markitdown_list_plugins()
    print(f"插件列表: {json.dumps(plugins, indent=2, ensure_ascii=False)}")
    
    print("工具函数测试完成")

if __name__ == "__main__":
    _test_tools()