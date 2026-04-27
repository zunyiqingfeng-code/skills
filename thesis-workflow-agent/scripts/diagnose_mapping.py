#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
诊断映射错误
检查常见的映射问题
"""

import os
import sys
import re
from pathlib import Path

def check_mapping_errors():
    """检查常见的映射错误"""
    print("=" * 60)
    print("诊断映射错误")
    print("=" * 60)
    
    print("常见的映射错误类型:")
    print("1. 章节编号映射错误")
    print("   - 原: '一、' → 目标: '第一章 '")
    print("   - 原: '二、' → 目标: '第二章 '")
    print("   - 检查是否正确替换了所有章节编号")
    
    print("\n2. 小节编号映射错误")
    print("   - 原: '2.1' → 目标: '1.1' (第一章小节)")
    print("   - 原: '3.1' → 目标: '2.1' (第二章小节)")
    print("   - 原: '7.1' → 目标: '5.1' (修复跳号)")
    print("   - 检查是否所有小节编号都已正确映射")
    
    print("\n3. 标题样式映射错误")
    print("   - '第六章...' 应映射到 '标题1' 样式")
    print("   - '6.1...' 应映射到 '标题2' 样式")
    print("   - '6.2.1...' 应映射到 '标题3' 样式")
    
    print("\n4. 逻辑衔接映射错误")
    print("   - '选取三大典型案例深入剖析' → '选取三大典型案例深入剖析（详见第六章案例分析）'")
    print("   - '研究发现' → '基于第六章的案例分析发现'")
    
    print("\n" + "=" * 60)
    print("检查脚本中的映射定义")
    print("=" * 60)
    
    # 检查simple_fix.py中的映射定义
    script_path = Path(__file__).parent / "simple_fix.py"
    if script_path.exists():
        print(f"检查 {script_path.name} 中的映射定义...")
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找章节映射
            chapter_pattern = r'"chapter_renumber":\s*{([^}]+)}'
            chapter_match = re.search(chapter_pattern, content, re.DOTALL)
            if chapter_match:
                print("\n章节映射定义:")
                print(chapter_match.group(1).strip())
            
            # 查找小节映射
            section_pattern = r'"section_renumber":\s*{([^}]+)}'
            section_match = re.search(section_pattern, content, re.DOTALL)
            if section_match:
                print("\n小节映射定义:")
                print(section_match.group(1).strip())
            
        except Exception as e:
            print(f"读取脚本失败: {e}")
    
    print("\n" + "=" * 60)
    print("映射错误排查步骤")
    print("=" * 60)
    print("1. 检查源文档中是否包含预期的模式")
    print("2. 检查映射字典是否正确定义了替换规则")
    print("3. 检查替换后文档是否包含预期的结果")
    print("4. 检查是否有遗漏的映射项")
    print("5. 检查是否有冲突的映射规则")
    
    print("\n" + "=" * 60)
    print("常见问题解决方案")
    print("=" * 60)
    print("问题1: 章节编号未正确替换")
    print("解决: 检查源文档中的章节编号格式是否与映射匹配")
    print("      例如: '一、' 可能实际上是 '一、 '（有空格）")
    
    print("\n问题2: 小节编号跳号未修复")
    print("解决: 检查第五章的小节编号是否为'7.x'而不是'5.x'")
    print("      确认映射规则包含 '7.x' → '5.x'")
    
    print("\n问题3: 标题样式未应用")
    print("解决: 检查Word文档中的样式名称")
    print("      可能是'标题1'、'Heading 1'或'标题 1'")
    
    print("\n问题4: 替换影响不该替换的内容")
    print("解决: 使用更精确的正则表达式")
    print("      例如: r'^2\\.\\d+' 只匹配行首的2.1等")
    
    return True

def check_document_for_issues(doc_path):
    """检查文档中的可能问题"""
    print("\n" + "=" * 60)
    print("文档问题检查指南")
    print("=" * 60)
    
    if not Path(doc_path).exists():
        print(f"[ERROR] 文档不存在: {doc_path}")
        return False
    
    print(f"文档: {Path(doc_path).name}")
    print("\n建议手动检查以下内容:")
    print("1. 打开文档，搜索'一、'、'二、'等原始编号")
    print("2. 搜索'2.1'、'3.1'等原始小节编号")
    print("3. 检查第六章是否包含正确内容")
    print("4. 检查目录是否更新")
    print("5. 检查字体和段落格式")
    
    return True

def main():
    """主函数"""
    print("毕业论文映射错误诊断工具")
    
    # 检查映射错误
    check_mapping_errors()
    
    # 检查最终提交文档
    doc_path = r"C:\Users\曾金昌\Desktop\毕业论文修复包\论文_最终提交版.docx"
    check_document_for_issues(doc_path)
    
    print("\n" + "=" * 60)
    print("诊断完成")
    print("=" * 60)
    print("请提供具体的错误信息，包括:")
    print("1. 哪个脚本出现了错误")
    print("2. 错误的具体消息")
    print("3. 错误发生时的操作步骤")
    print("4. 期望的结果和实际的结果")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)