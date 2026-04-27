#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
质量检查示例
==========================
演示如何检查论文质量和格式合规性
"""

import os
import sys
import json

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scripts_dir = os.path.join(project_root, "scripts")
sys.path.insert(0, scripts_dir)

try:
    from quality_checker import QualityChecker, create_quality_checker
    print("✓ 模块导入成功")
except ImportError as e:
    print(f"✗ 模块导入失败: {e}")
    sys.exit(1)

def load_example_content():
    """加载示例内容"""
    example_file = os.path.join(project_root, "examples", "example_thesis_content.json")
    
    if os.path.exists(example_file):
        with open(example_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        # 创建示例内容
        return {
            "title": "基于深度学习的图像分类算法研究",
            "author": "李四",
            "school": "某某大学",
            "major": "计算机科学与技术",
            "advisor": "王教授",
            "year": "2026",
            "abstract_zh": "本文研究了基于深度学习的图像分类问题。首先分析了传统图像分类方法的局限性，然后提出了基于卷积神经网络的改进算法。",
            "keywords_zh": ["深度学习", "图像分类", "卷积神经网络"],
            "abstract_en": "This paper studies the problem of image classification based on deep learning.",
            "keywords_en": ["deep learning", "image classification", "convolutional neural network"],
            "chapters": [
                {
                    "title": "第一章 绪论",
                    "sections": [
                        {
                            "title": "1.1 研究背景",
                            "content": "随着人工智能技术的发展...",
                            "subsections": []
                        }
                    ]
                }
            ],
            "references": [
                "[1] 作者. 文章标题[J]. 期刊名, 2020, 35(3): 1-10."
            ]
        }

def main():
    """主函数"""
    print("=" * 60)
    print("质量检查示例")
    print("=" * 60)
    
    # 配置文件路径
    config_dir = os.path.join(project_root, "config", "formats")
    format_file = os.path.join(config_dir, "fujian_tech_college.json")
    
    if not os.path.exists(format_file):
        print(f"✗ 格式规范文件不存在: {format_file}")
        return
    
    print(f"使用格式规范: {format_file}")
    
    # 创建质量检查器
    checker = create_quality_checker(format_file)
    print("✓ 质量检查器创建成功")
    
    # 加载示例内容
    content = load_example_content()
    print("✓ 示例内容加载成功")
    
    print(f"\n检查论文内容:")
    print(f"  标题: {content['title']}")
    print(f"  作者: {content['author']}")
    print(f"  章节数: {len(content.get('chapters', []))}")
    print(f"  参考文献数: {len(content.get('references', []))}")
    
    # 检查内容完整性
    print("\n1. 内容完整性检查")
    print("-" * 40)
    
    content_result = checker.check_content_completeness(content)
    
    print(f"检查结果: {'通过 ✓' if content_result['passed'] else '未通过 ✗'}")
    print(f"错误数: {len(content_result['content_errors'])}")
    print(f"警告数: {len(content_result['content_warnings'])}")
    
    if content_result['content_errors']:
        print("\n内容错误:")
        for error in content_result['content_errors']:
            print(f"  ✗ {error}")
    
    if content_result['content_warnings']:
        print("\n内容警告:")
        for warning in content_result['content_warnings']:
            print(f"  ⚠ {warning}")
    
    # 检查格式合规性
    print("\n2. 格式合规性检查")
    print("-" * 40)
    
    # 模拟文档格式信息
    document_info = {
        "margins": {
            "top": 2.54,  # 符合规范
            "bottom": 2.54,
            "left": 3.17,
            "right": 3.17
        },
        "fonts": [
            {"type": "论文题目", "name": "黑体", "size": 18},  # 符合规范
            {"type": "正文", "name": "宋体", "size": 12},      # 符合规范
            {"type": "一级标题", "name": "黑体", "size": 16}   # 符合规范
        ],
        "paragraph": {
            "line_spacing": 1.5,  # 符合规范
            "indent": 2.0         # 符合规范
        },
        "sections": [
            "封面页", "中文摘要页", "英文摘要页", "目录页", 
            "第一章 绪论", "第二章 相关技术", "参考文献"
        ],
        "references": content.get("references", [])
    }
    
    format_result = checker.check_document_format(document_info)
    
    print(f"检查结果: {'通过 ✓' if format_result['passed'] else '未通过 ✗'}")
    print(f"格式错误数: {len(format_result['format_errors'])}")
    print(f"结构问题数: {len(format_result['structure_issues'])}")
    
    if format_result['format_errors']:
        print("\n格式错误:")
        for error in format_result['format_errors']:
            print(f"  ✗ {error}")
    
    if format_result['structure_issues']:
        print("\n结构问题:")
        for issue in format_result['structure_issues']:
            print(f"  ⚠ {issue}")
    
    # 生成完整报告
    print("\n3. 生成质量检查报告")
    print("-" * 40)
    
    report = checker.generate_report(format_result, content_result)
    
    print(f"总体状态: {'通过 ✓' if report['overall_passed'] else '未通过 ✗'}")
    print(f"总错误数: {report['total_errors']}")
    print(f"总警告数: {report['total_warnings']}")
    
    print("\n改进建议:")
    for recommendation in report['recommendations']:
        print(f"  • {recommendation}")
    
    # 保存报告
    save_option = input("\n是否保存质量检查报告？(y/n): ").strip().lower()
    
    if save_option == 'y':
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        report_path = os.path.join(desktop, "论文质量检查报告.json")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        # 同时生成易读的文本报告
        txt_path = os.path.join(desktop, "论文质量检查报告.txt")
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("论文质量检查报告\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"论文标题: {content['title']}\n")
            f.write(f"作者: {content['author']}\n")
            f.write(f"检查时间: 2026-04-10\n\n")
            
            f.write(f"总体状态: {'通过' if report['overall_passed'] else '未通过'}\n")
            f.write(f"总错误数: {report['total_errors']}\n")
            f.write(f"总警告数: {report['total_warnings']}\n\n")
            
            if content_result['content_errors']:
                f.write("内容错误:\n")
                for error in content_result['content_errors']:
                    f.write(f"  ✗ {error}\n")
                f.write("\n")
            
            if content_result['content_warnings']:
                f.write("内容警告:\n")
                for warning in content_result['content_warnings']:
                    f.write(f"  ⚠ {warning}\n")
                f.write("\n")
            
            if format_result['format_errors']:
                f.write("格式错误:\n")
                for error in format_result['format_errors']:
                    f.write(f"  ✗ {error}\n")
                f.write("\n")
            
            f.write("改进建议:\n")
            for recommendation in report['recommendations']:
                f.write(f"  • {recommendation}\n")
        
        print(f"✓ JSON报告已保存到: {report_path}")
        print(f"✓ 文本报告已保存到: {txt_path}")
    
    print("\n质量检查完成！")

if __name__ == "__main__":
    main()