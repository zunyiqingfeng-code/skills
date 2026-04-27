#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复论文小节编号和插入案例分析章节
"""

import os
import sys
import re
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from thesis_editor import ThesisEditor

def fix_section_numbers(editor):
    """修复小节编号"""
    print("=" * 60)
    print("修复小节编号")
    print("=" * 60)
    
    # 小节编号映射
    section_mapping = [
        ("2.1", "1.1"),
        ("2.2", "1.2"),
        ("2.3", "1.3"),
        ("2.4", "1.4"),
        ("3.1", "2.1"),
        ("3.2", "2.2"),
        ("3.3", "2.3"),
        ("3.4", "2.4"),
        ("4.1", "3.1"),
        ("4.2", "3.2"),
        ("4.3", "3.3"),
        ("4.4", "3.4"),
        ("5.1", "4.1"),
        ("5.2", "4.2"),
        ("5.3", "4.3"),
        ("5.4", "4.4"),
        ("5.5", "4.5"),
        ("7.1", "5.1"),
        ("7.2", "5.2"),
        ("7.3", "5.3"),
        ("7.4", "5.4"),
        ("8.1", "7.1"),
        ("8.2", "7.2"),
        ("8.3", "7.3"),
        ("9.1", "8.1"),
        ("9.2", "8.2"),
        ("9.3", "8.3"),
        ("9.4", "8.4"),
    ]
    
    changes = 0
    for old, new in section_mapping:
        try:
            # 替换小节编号（可能后跟空格或中文）
            editor.replace_text(old, new)
            print(f"[OK] 替换: '{old}' -> '{new}'")
            changes += 1
        except Exception as e:
            print(f"[WARN] 替换失败 '{old}': {e}")
    
    print(f"\n总计完成 {changes} 个小节编号替换")
    return changes

def insert_case_study_chapter(editor):
    """插入案例分析章节"""
    print("\n" + "=" * 60)
    print("插入案例分析章节")
    print("=" * 60)
    
    # 读取案例分析内容
    content_file = Path(__file__).parent / "case_study_content.txt"
    if not content_file.exists():
        print(f"[ERROR] 案例分析内容文件不存在: {content_file}")
        return False
    
    try:
        with open(content_file, 'r', encoding='utf-8') as f:
            case_study_content = f.read()
    except Exception as e:
        print(f"[ERROR] 读取案例分析内容失败: {e}")
        return False
    
    print(f"案例分析内容长度: {len(case_study_content)} 字符")
    
    # 查找第五章结束位置（通过查找"第五章"标题后的位置）
    # 由于ThesisEditor没有直接的查找插入方法，我们暂时跳过实际插入
    # 但我们可以提供内容，让用户手动插入
    print("\n[INFO] 案例分析章节内容已准备就绪")
    print("需要在第五章之后手动插入以下内容：")
    print("\n" + "-" * 60)
    print(case_study_content[:500] + "...")  # 显示前500字符
    print("-" * 60)
    print("\n完整内容保存在: case_study_content.txt")
    
    # 实际上，我们可以尝试在文档末尾添加，但这不符合章节顺序
    # 暂时不自动插入，因为定位复杂
    
    return True

def main():
    """主函数"""
    print("论文小节编号修复工具")
    
    # 输入文档路径
    doc_path = r"C:\Users\曾金昌\Desktop\论文修改版.docx"
    if not Path(doc_path).exists():
        print(f"[ERROR] 文档不存在: {doc_path}")
        return False
    
    # 输出文档路径
    output_path = r"C:\Users\曾金昌\Desktop\论文最终版.docx"
    
    try:
        # 打开文档
        print(f"打开文档: {Path(doc_path).name}")
        editor = ThesisEditor(doc_path, visible=False)
        
        # 修复小节编号
        fix_section_numbers(editor)
        
        # 插入案例分析章节（提供内容，但不实际插入）
        insert_case_study_chapter(editor)
        
        # 保存文档
        editor.save_document(output_path)
        print(f"\n[OK] 文档已保存: {output_path}")
        print("\n[注意] 案例分析章节需要手动插入到第五章之后")
        print("      请使用Word打开文档，在第五章后插入case_study_content.txt的内容")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 修复过程出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)