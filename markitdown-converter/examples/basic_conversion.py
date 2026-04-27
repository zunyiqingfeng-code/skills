#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
基本转换示例 - 演示如何使用markitdown-converter技能
"""

import sys
import os
from pathlib import Path

# 添加技能脚本目录到路径
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

# 导入技能模块
try:
    from scripts.markitdown_wrapper import (
        convert_file,
        convert_to_markdown,
        batch_convert,
        MarkItDownWrapper
    )
    from scripts.tool_registry import (
        markitdown_convert_file,
        markitdown_batch_convert,
        markitdown_get_info
    )
    print("✓ 成功导入markitdown-converter技能")
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    print("请确保已安装依赖: pip install 'markitdown[all]'")
    sys.exit(1)

def example_single_file_conversion():
    """示例1: 单文件转换"""
    print("\n" + "="*60)
    print("示例1: 单文件转换")
    print("="*60)
    
    # 创建一个示例文本文件用于测试
    test_file = Path("test_document.txt")
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("""# 测试文档

这是一个用于测试MarkItDown转换的示例文档。

## 章节一: 介绍

MarkItDown是一个强大的文档转换工具，支持多种格式。

### 特性列表

1. 支持PDF、Word、Excel、PPT等格式
2. 保留文档结构和格式
3. 支持OCR图像识别
4. 批量处理能力

## 章节二: 使用示例

**重要提示**: 转换结果将保持原始文档的层级结构。

| 功能 | 描述 | 状态 |
|------|------|------|
| 单文件转换 | 转换单个文件为Markdown | ✓ 支持 |
| 批量处理 | 批量转换文件夹中的文件 | ✓ 支持 |
| OCR识别 | 提取图片中的文字 | ✓ 支持 |
| Azure服务 | 使用云端文档分析 | ⚠ 可选 |

---

转换完成时间: 2025年1月
""")
    
    print(f"创建测试文件: {test_file}")
    
    # 方法1: 使用convert_file函数（返回字典）
    print("\n方法1: 使用convert_file函数")
    result = convert_file(test_file, output_path="test_document.md")
    
    if result["success"]:
        print(f"✓ 转换成功!")
        print(f"  输出文件: {result.get('output_file')}")
        print(f"  处理时间: {result.get('processing_time', 0):.2f}秒")
        print(f"  文件大小: {result.get('file_size', 0)}字节")
        
        # 显示预览
        preview = result.get('text_content', '')[:300]
        print(f"\nMarkdown预览 (前300字符):")
        print("-"*40)
        print(preview)
        print("-"*40)
    else:
        print(f"✗ 转换失败: {result.get('error')}")
    
    # 方法2: 使用convert_to_markdown函数（返回文本）
    print("\n方法2: 使用convert_to_markdown函数")
    try:
        markdown_text = convert_to_markdown(test_file)
        print(f"✓ 成功获取Markdown文本")
        print(f"  文本长度: {len(markdown_text)}字符")
        print(f"  前100字符: {markdown_text[:100]}...")
    except Exception as e:
        print(f"✗ 获取Markdown文本失败: {e}")
    
    # 方法3: 使用MarkItDownWrapper类
    print("\n方法3: 使用MarkItDownWrapper类")
    wrapper = MarkItDownWrapper(enable_plugins=False)
    result = wrapper.convert(test_file, output_path="test_document_wrapper.md")
    
    if result["success"]:
        print(f"✓ Wrapper转换成功!")
        print(f"  输出文件: {result.get('output_file')}")
    else:
        print(f"✗ Wrapper转换失败: {result.get('error')}")
    
    # 方法4: 使用工具注册函数
    print("\n方法4: 使用工具注册函数")
    tool_result = markitdown_convert_file(
        str(test_file),
        output_path="test_document_tool.md",
        enable_plugins=False
    )
    
    if tool_result["success"]:
        print(f"✓ 工具函数转换成功!")
        print(f"  文本预览: {tool_result.get('text_preview', '')[:100]}...")
    else:
        print(f"✗ 工具函数转换失败: {tool_result.get('error')}")
    
    # 清理测试文件
    test_file.unlink()
    for output_file in ["test_document.md", "test_document_wrapper.md", "test_document_tool.md"]:
        if Path(output_file).exists():
            Path(output_file).unlink()
    
    print("\n示例1完成!")

def example_batch_conversion():
    """示例2: 批量转换"""
    print("\n" + "="*60)
    print("示例2: 批量转换（模拟）")
    print("="*60)
    
    # 创建模拟的输入目录和文件
    input_dir = Path("test_input")
    output_dir = Path("test_output")
    
    # 清理旧目录
    if input_dir.exists():
        import shutil
        shutil.rmtree(input_dir)
    if output_dir.exists():
        import shutil
        shutil.rmtree(output_dir)
    
    # 创建测试目录结构
    input_dir.mkdir()
    (input_dir / "subfolder").mkdir()
    
    # 创建测试文件
    test_files = [
        input_dir / "document1.txt",
        input_dir / "document2.txt", 
        input_dir / "subfolder" / "document3.txt",
        input_dir / "data.csv"
    ]
    
    for file_path in test_files:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"# {file_path.name}\n\n这是{file_path.name}的内容。\n\n创建时间: 2025年")
    
    print(f"创建测试目录结构:")
    print(f"  输入目录: {input_dir}")
    print(f"  输出目录: {output_dir}")
    print(f"  测试文件数: {len(test_files)}")
    
    # 使用批量转换函数
    print("\n执行批量转换...")
    result = markitdown_batch_convert(
        str(input_dir),
        str(output_dir),
        recursive=True,
        file_patterns=["*.txt", "*.csv"]
    )
    
    if result["success"]:
        print(f"✓ 批量转换完成!")
        print(f"  总文件数: {result['total_files']}")
        print(f"  成功: {result['successful']}")
        print(f"  失败: {result['failed']}")
        print(f"  成功率: {result['success_rate']:.1%}")
        
        # 显示处理的文件
        print(f"\n处理的文件:")
        for i, file_info in enumerate(result.get('processed_files', [])[:3], 1):
            print(f"  {i}. {file_info.get('input', '')} -> {file_info.get('output', '')}")
        
        if len(result.get('processed_files', [])) > 3:
            print(f"  ... 还有{len(result.get('processed_files', [])) - 3}个文件")
        
        # 检查输出文件
        if output_dir.exists():
            md_files = list(output_dir.rglob("*.md"))
            print(f"\n生成的Markdown文件: {len(md_files)}个")
            for md_file in md_files[:3]:
                print(f"  - {md_file}")
    else:
        print(f"✗ 批量转换失败: {result.get('error')}")
    
    # 清理测试目录
    import shutil
    if input_dir.exists():
        shutil.rmtree(input_dir)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    print("\n示例2完成!")

def example_skill_info():
    """示例3: 获取技能信息"""
    print("\n" + "="*60)
    print("示例3: 获取技能信息")
    print("="*60)
    
    info = markitdown_get_info()
    
    if info.get("success", False):
        print("✓ 成功获取技能信息")
        print(f"\n技能名称: {info.get('skill_name')}")
        print(f"技能版本: {info.get('skill_version')}")
        print(f"MarkItDown可用: {info.get('markitdown_available')}")
        
        if info.get('markitdown_version'):
            print(f"MarkItDown版本: {info.get('markitdown_version')}")
        
        print(f"\n支持的格式:")
        for fmt in info.get('supported_formats', []):
            print(f"  • {fmt}")
        
        print(f"\n高级功能:")
        for feature in info.get('advanced_features', []):
            print(f"  • {feature}")
    else:
        print(f"✗ 获取技能信息失败: {info.get('error')}")

def main():
    """主函数"""
    print("MarkItDown转换技能 - 基本使用示例")
    print("="*60)
    
    # 检查依赖
    try:
        from markitdown import MarkItDown
        print("✓ MarkItDown依赖检查通过")
    except ImportError:
        print("✗ MarkItDown未安装")
        print("请运行: pip install 'markitdown[all]'")
        return
    
    # 运行示例
    example_skill_info()
    example_single_file_conversion()
    example_batch_conversion()
    
    print("\n" + "="*60)
    print("所有示例完成!")
    print("="*60)
    
    # 使用提示
    print("\n使用提示:")
    print("1. 在实际使用中，将测试文件替换为真实的PDF、Word、Excel等文件")
    print("2. 对于图片文件，可以使用OCR功能提取文字")
    print("3. 对于大量文件，使用批量处理功能提高效率")
    print("4. 高级功能需要额外配置（如Azure服务、LLM API等）")

if __name__ == "__main__":
    main()