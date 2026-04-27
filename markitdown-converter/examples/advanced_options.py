#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
高级选项示例 - 演示MarkItDown的高级功能
包括OCR、Azure Document Intelligence、插件系统等
"""

import sys
import os
import json
from pathlib import Path
from typing import Dict, Any

# 添加技能脚本目录到路径
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

# 导入技能模块
try:
    from scripts.markitdown_wrapper import (
        convert_with_ocr,
        convert_with_azure,
        list_plugins,
        MarkItDownWrapper
    )
    from scripts.tool_registry import (
        markitdown_convert_with_options,
        markitdown_list_plugins
    )
    print("✓ 成功导入markitdown-converter技能")
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    print("请确保已安装依赖: pip install 'markitdown[all]'")
    sys.exit(1)

def example_ocr_functionality():
    """示例1: OCR功能演示"""
    print("\n" + "="*60)
    print("示例1: OCR图像文字识别功能")
    print("="*60)
    
    # 注意：实际使用需要真实的图片文件
    # 这里演示如何使用OCR功能
    
    print("OCR功能允许从图片和扫描的PDF中提取文字:")
    print("  1. 图片文件 (.jpg, .png, .bmp等)")
    print("  2. 扫描的PDF文档")
    print("  3. 包含图片的Word/PPT文档")
    
    print("\n使用OCR功能需要:")
    print("  1. 安装OCR插件: pip install markitdown-ocr")
    print("  2. 配置LLM客户端（如OpenAI）")
    print("  3. 准备包含文字的图片文件")
    
    # 演示代码结构（假设有图片文件）
    demo_code = '''
# OCR转换示例代码
from scripts.markitdown_wrapper import convert_with_ocr
from openai import OpenAI

# 初始化LLM客户端
client = OpenAI(api_key="your-api-key")

# 转换包含文字的图片
result = convert_with_ocr(
    "scanned_document.jpg",
    llm_client=client,
    llm_model="gpt-4o",  # 或 "gpt-4-vision-preview"
    output_path="extracted_text.md"
)

if result["success"]:
    print(f"OCR转换成功!")
    print(f"提取的文字已保存到: {result['output_file']}")
else:
    print(f"OCR转换失败: {result.get('error')}")
'''
    
    print("\n示例代码:")
    print("-"*40)
    print(demo_code)
    print("-"*40)
    
    # 测试插件列表
    print("\n检查可用插件...")
    plugins_result = markitdown_list_plugins()
    
    if plugins_result["success"]:
        plugins = plugins_result.get("available_plugins", [])
        if plugins:
            print(f"找到 {len(plugins)} 个插件:")
            for plugin in plugins:
                print(f"  • {plugin}")
                
            # 检查是否有OCR插件
            ocr_plugins = [p for p in plugins if 'ocr' in p.lower()]
            if ocr_plugins:
                print(f"\n✓ 发现OCR插件: {', '.join(ocr_plugins)}")
            else:
                print(f"\n⚠ 未发现OCR插件，需要安装: pip install markitdown-ocr")
        else:
            print("⚠ 未找到插件，插件系统可能未启用")
    else:
        print(f"✗ 获取插件列表失败: {plugins_result.get('error')}")
    
    print("\nOCR示例完成（需要实际图片文件进行测试）")

def example_azure_document_intelligence():
    """示例2: Azure Document Intelligence功能"""
    print("\n" + "="*60)
    print("示例2: Azure Document Intelligence")
    print("="*60)
    
    print("Azure Document Intelligence是微软的云端文档分析服务:")
    print("  优势:")
    print("    • 高精度的文字识别")
    print("    • 强大的版面分析")
    print("    • 表格和表单提取")
    print("    • 多语言支持")
    
    print("\n使用前需要:")
    print("  1. 创建Azure账户和Document Intelligence资源")
    print("  2. 获取终结点和API密钥")
    print("  3. 安装Azure依赖: pip install 'markitdown[az-doc-intel]'")
    
    # 演示代码结构
    demo_code = '''
# Azure Document Intelligence示例代码
from scripts.markitdown_wrapper import convert_with_azure

# Azure配置（从环境变量或配置文件中读取）
AZURE_ENDPOINT = "https://your-resource.cognitiveservices.azure.com/"
AZURE_API_KEY = "your-api-key-here"

# 使用Azure服务转换文档
result = convert_with_azure(
    "complex_document.pdf",
    endpoint=AZURE_ENDPOINT,
    api_key=AZURE_API_KEY,
    output_path="azure_converted.md"
)

if result["success"]:
    print(f"Azure转换成功!")
    print(f"  服务: {result.get('service')}")
    print(f"  输出文件: {result.get('output_file')}")
    print(f"  元数据: {json.dumps(result.get('metadata', {}), indent=2)}")
else:
    print(f"Azure转换失败: {result.get('error')}")
'''
    
    print("\n示例代码:")
    print("-"*40)
    print(demo_code)
    print("-"*40)
    
    # 检查Azure依赖
    print("\n检查Azure依赖...")
    try:
        import azure.ai.documentintelligence
        import azure.identity
        print("✓ Azure Document Intelligence依赖已安装")
    except ImportError:
        print("⚠ Azure依赖未安装，运行: pip install 'markitdown[az-doc-intel]'")
    
    print("\nAzure示例完成（需要Azure账户和资源进行测试）")

def example_advanced_options():
    """示例3: 高级选项配置"""
    print("\n" + "="*60)
    print("示例3: 高级选项配置")
    print("="*60)
    
    print("MarkItDown支持多种高级选项:")
    print("  1. 自定义LLM提示词")
    print("  2. 插件系统配置")
    print("  3. 超时设置")
    print("  4. 自定义转换参数")
    
    # 创建高级选项配置
    advanced_options = {
        "enable_plugins": True,
        "llm_model": "gpt-4o",
        "llm_prompt": "请详细描述图片中的内容，包括文字、物体和场景",
        "timeout": 60,  # 秒
        "custom_param": "value"
    }
    
    print("\n高级选项配置示例:")
    print(json.dumps(advanced_options, indent=2, ensure_ascii=False))
    
    # 演示使用高级选项
    demo_code = '''
# 高级选项使用示例
from scripts.tool_registry import markitdown_convert_with_options

# 配置高级选项
options = {
    "enable_plugins": True,
    "llm_model": "gpt-4o",
    "llm_prompt": "提取图片中的所有文字，保持原始格式",
    "timeout": 120,
    "custom_setting": "high_quality"
}

# 使用高级选项转换文件
result = markitdown_convert_with_options(
    "document_with_images.pdf",
    output_path="high_quality_conversion.md",
    options=options
)

# 分析结果
if result["success"]:
    print(f"高级转换成功!")
    print(f"  使用的选项: {result.get('options_used', {})}")
    print(f"  处理时间: {result.get('processing_time', 0):.2f}秒")
    print(f"  输出文件: {result.get('output_file')}")
    
    # 显示文本预览
    preview = result.get('text_preview', '')
    if len(preview) > 200:
        print(f"  预览: {preview[:200]}...")
    else:
        print(f"  预览: {preview}")
else:
    print(f"高级转换失败: {result.get('error')}")
'''
    
    print("\n示例代码:")
    print("-"*40)
    print(demo_code)
    print("-"*40)
    
    # 测试高级选项（使用模拟文件）
    print("\n测试高级选项（模拟）...")
    
    # 创建模拟文件
    test_file = Path("test_advanced.txt")
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("# 高级选项测试文件\n\n这是一个测试高级选项的文件。")
    
    # 使用高级选项
    test_options = {
        "enable_plugins": False,
        "timeout": 30
    }
    
    result = markitdown_convert_with_options(
        str(test_file),
        options=test_options
    )
    
    if result["success"]:
        print(f"✓ 高级选项测试成功!")
        print(f"  使用的选项: {result.get('options_used', {})}")
    else:
        print(f"✗ 高级选项测试失败: {result.get('error')}")
    
    # 清理
    if test_file.exists():
        test_file.unlink()
    
    print("\n高级选项示例完成!")

def example_custom_wrapper():
    """示例4: 自定义包装器使用"""
    print("\n" + "="*60)
    print("示例4: 自定义MarkItDownWrapper")
    print("="*60)
    
    print("MarkItDownWrapper类提供灵活的配置选项:")
    
    # 演示不同的配置方式
    configs = [
        {
            "name": "基本配置",
            "kwargs": {"enable_plugins": False},
            "description": "仅使用基本功能"
        },
        {
            "name": "插件配置",
            "kwargs": {"enable_plugins": True},
            "description": "启用插件系统"
        },
        {
            "name": "LLM配置",
            "kwargs": {
                "enable_plugins": True,
                "llm_model": "gpt-4o",
                "llm_prompt": "详细描述图片内容"
            },
            "description": "使用LLM进行图像描述"
        },
        {
            "name": "Azure配置",
            "kwargs": {
                "docintel_endpoint": "https://endpoint.cognitiveservices.azure.com/",
                "docintel_key": "api-key-here"
            },
            "description": "使用Azure Document Intelligence"
        }
    ]
    
    print("\n可用配置示例:")
    for i, config in enumerate(configs, 1):
        print(f"\n{i}. {config['name']}:")
        print(f"   描述: {config['description']}")
        print(f"   参数: {json.dumps(config['kwargs'], ensure_ascii=False)}")
    
    # 演示代码
    demo_code = '''
# 自定义包装器示例
from scripts.markitdown_wrapper import MarkItDownWrapper

# 创建自定义配置的包装器
wrapper = MarkItDownWrapper(
    enable_plugins=True,
    llm_model="gpt-4o",
    llm_prompt="提取所有文字信息",
    timeout=60
)

# 使用包装器转换文件
result = wrapper.convert(
    "input_document.pdf",
    output_path="custom_conversion.md"
)

# 批量处理示例
from scripts.markitdown_wrapper import BatchProcessor

processor = BatchProcessor(
    input_dir="documents/",
    output_dir="markdown_output/",
    recursive=True,
    file_patterns=["*.pdf", "*.docx", "*.jpg"]
)

# 使用自定义包装器进行批量处理
batch_result = processor.process(wrapper)

print(f"批量处理结果:")
print(f"  总文件: {batch_result.get('total_files')}")
print(f"  成功: {batch_result.get('successful')}")
print(f"  失败: {batch_result.get('failed')}")
'''
    
    print("\n示例代码:")
    print("-"*40)
    print(demo_code)
    print("-"*40)
    
    print("\n自定义包装器示例完成!")

def main():
    """主函数"""
    print("MarkItDown转换技能 - 高级功能示例")
    print("="*60)
    
    # 运行示例
    example_ocr_functionality()
    example_azure_document_intelligence()
    example_advanced_options()
    example_custom_wrapper()
    
    print("\n" + "="*60)
    print("高级功能示例完成!")
    print("="*60)
    
    # 使用建议
    print("\n使用建议:")
    print("1. OCR功能: 适用于扫描文档、图片文字提取")
    print("2. Azure服务: 适用于高精度、复杂文档分析")
    print("3. 高级选项: 根据具体需求定制转换行为")
    print("4. 自定义包装器: 适合集成到大型项目中")
    
    print("\n依赖安装提示:")
    print("  基本功能: pip install 'markitdown[all]'")
    print("  OCR功能: pip install markitdown-ocr openai")
    print("  Azure功能: pip install 'markitdown[az-doc-intel]'")
    print("  完整功能: pip install 'markitdown[all]' markitdown-ocr openai")

if __name__ == "__main__":
    main()