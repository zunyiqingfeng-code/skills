#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
格式规范化示例
==========================
演示如何应用格式规范到现有论文文档
"""

import os
import sys

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scripts_dir = os.path.join(project_root, "scripts")
sys.path.insert(0, scripts_dir)

try:
    from format_manager import FormatManager
    from word_connect import WordConnect
    print("✓ 模块导入成功")
except ImportError as e:
    print(f"✗ 模块导入失败: {e}")
    sys.exit(1)

def main():
    """主函数"""
    print("=" * 60)
    print("格式规范化示例")
    print("=" * 60)
    
    # 配置文件路径
    config_dir = os.path.join(project_root, "config", "formats")
    format_file = os.path.join(config_dir, "fujian_tech_college.json")
    
    if not os.path.exists(format_file):
        print(f"✗ 格式规范文件不存在: {format_file}")
        return
    
    print(f"使用格式规范: {format_file}")
    
    # 创建格式管理器
    format_manager = FormatManager(format_file)
    
    # 显示格式规范信息
    print("\n格式规范信息:")
    print("-" * 40)
    config = format_manager.get_config()
    print(f"学校名称: {config.get('学校名称', '未知')}")
    print(f"论文类型: {config.get('论文类型', '未知')}")
    
    page_setup = config.get("页面设置", {})
    print(f"纸张大小: {page_setup.get('纸张', '未知')}")
    print(f"页边距: 上{page_setup.get('上边距', '未知')}, 下{page_setup.get('下边距', '未知')}")
    print(f"         左{page_setup.get('左边距', '未知')}, 右{page_setup.get('右边距', '未知')}")
    
    # 模拟文档格式检查
    print("\n模拟格式检查:")
    print("-" * 40)
    
    test_document = {
        "margins": {"top": 2.0, "bottom": 2.0, "left": 3.0, "right": 3.0},
        "fonts": [
            {"type": "论文题目", "name": "黑体", "size": 18},
            {"type": "正文", "name": "宋体", "size": 12}
        ],
        "paragraph": {"line_spacing": 1.0, "indent": 0}
    }
    
    # 检查格式符合性
    print("检查当前文档格式:")
    print(f"  页边距: {test_document['margins']}")
    print(f"  字体样式: {test_document['fonts']}")
    print(f"  段落格式: {test_document['paragraph']}")
    
    # 应用格式规范（演示）
    print("\n格式规范要求:")
    print("-" * 40)
    
    # 显示字体规范
    font_rules = config.get("字体规范", {})
    print("字体规范:")
    for element, font in font_rules.items():
        print(f"  {element}: {font}")
    
    # 显示字号规范
    size_rules = config.get("字号规范", {})
    print("\n字号规范:")
    for element, size in size_rules.items():
        print(f"  {element}: {size}")
    
    # 显示段落格式
    para_rules = config.get("段落格式", {})
    print("\n段落格式:")
    for element, value in para_rules.items():
        print(f"  {element}: {value}")
    
    # 实际应用格式（可选）
    print("\n实际应用格式到Word文档:")
    print("1. 连接Word应用程序")
    print("2. 打开目标文档")
    print("3. 应用页面设置")
    print("4. 应用字体和段落格式")
    print("5. 保存文档")
    
    # 询问是否实际执行
    response = input("\n是否实际执行格式应用？(y/n): ").strip().lower()
    
    if response == 'y':
        try:
            # 连接Word
            word = WordConnect(visible=True)
            print("✓ Word连接成功")
            
            # 创建新文档或打开现有文档
            doc = word.create_document()
            print("✓ 新文档创建成功")
            
            # 应用格式
            print("正在应用格式规范...")
            format_manager.apply_to_document(doc)
            
            # 保存文档
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            output_path = os.path.join(desktop, "格式化示例.docx")
            doc.SaveAs(output_path)
            print(f"✓ 文档已保存: {output_path}")
            
            # 关闭文档
            word.close_document(doc)
            print("✓ 文档已关闭")
            
        except Exception as e:
            print(f"✗ 格式应用失败: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("跳过实际格式应用，仅显示演示信息")
    
    print("\n格式规范化完成！")

if __name__ == "__main__":
    main()