#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试文档分析器
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from document_analyzer import DocumentAnalyzer

def main():
    """主测试函数"""
    doc_path = r'C:\Users\曾金昌\Desktop\毕业论文_修改版.docx'
    
    if not os.path.exists(doc_path):
        print(f"文档不存在: {doc_path}")
        return
    
    print(f"分析文档: {doc_path}")
    
    try:
        # 创建分析器
        analyzer = DocumentAnalyzer(doc_path)
        
        # 执行分析
        result = analyzer.analyze()
        
        print("[OK] 文档分析完成")
        print(f"  段落数: {result['basic_info']['paragraphs_count']}")
        print(f"  表格数: {result['basic_info']['tables_count']}")
        print(f"  图片数: {result['basic_info']['images_count']}")
        print(f"  总字数: {result['content_stats']['total_words']}")
        print(f"  估计页数: {result['content_stats']['estimated_pages']}")
        print(f"  标题数: {len(result['structure']['headings'])}")
        print(f"  发现问题: {len(result['issues'])}")
        
        # 显示问题
        if result['issues']:
            print("\n发现问题:")
            for i, issue in enumerate(result['issues'], 1):
                print(f"  {i}. [{issue['severity']}] {issue['description']}")
                print(f"     建议: {issue['suggestion']}")
        
        # 显示章节结构
        if result['structure']['chapters']:
            print("\n章节结构:")
            for chapter in result['structure']['chapters']:
                print(f"  - {chapter['title']}")
                for section in chapter['sections']:
                    print(f"    * {section['title']}")
                    for subsection in section['subsections']:
                        print(f"      + {subsection['title']}")
        
        # 生成报告
        report_file = "document_analysis_report.md"
        analyzer.generate_report(report_file)
        print(f"\n[OK] 分析报告已生成: {report_file}")
        
        # 显示报告摘要
        print("\n报告摘要:")
        with open(report_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines[:20]:  # 显示前20行
                print(line.rstrip())
        
    except Exception as e:
        print(f"[ERROR] 分析失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

