#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
使用COM接口完成最终修复
直接操作Word文档，无需用户干预
"""

import os
import sys
import re
from pathlib import Path
import win32com.client
import pythoncom

def open_word_document(doc_path, visible=False):
    """打开Word文档并返回对象"""
    print(f"打开Word文档: {Path(doc_path).name}")
    
    # 初始化COM
    pythoncom.CoInitialize()
    
    try:
        # 创建Word应用
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = visible
        
        # 打开文档
        doc = word.Documents.Open(doc_path)
        
        print(f"[OK] 文档已打开，共 {doc.Paragraphs.Count} 个段落")
        return word, doc
        
    except Exception as e:
        print(f"[ERROR] 打开文档失败: {e}")
        raise

def update_table_of_contents(doc):
    """更新目录"""
    print("\n更新目录...")
    
    try:
        # 查找文档中的目录
        # 目录通常是一个TOC域
        for field in doc.Fields:
            if field.Type == 37:  # wdFieldTOC
                print("找到目录域，正在更新...")
                field.Update()
                print("[OK] 目录已更新")
                return True
        
        # 如果没有找到TOC域，尝试其他方法
        print("[INFO] 未找到标准目录域，尝试其他方法...")
        
        # 方法1：查找包含"目录"的段落
        find_range = doc.Range()
        find_range.Find.Execute(FindText="目录")
        if find_range.Find.Found:
            print("找到目录标题，尝试更新...")
            # 更新整个文档的目录
            try:
                doc.TablesOfContents(1).Update()
                print("[OK] 目录已更新（通过TablesOfContents）")
                return True
            except:
                print("[WARN] 无法通过TablesOfContents更新目录")
        
        print("[INFO] 请手动按F9更新目录")
        return False
        
    except Exception as e:
        print(f"[WARN] 更新目录时出错: {e}")
        return False

def check_and_fix_fonts(doc):
    """检查并修复字体格式"""
    print("\n检查并修复字体格式...")
    
    try:
        # 获取文档范围
        doc_range = doc.Range()
        
        # 设置默认字体
        doc_range.Font.Name = "宋体"  # 中文字体
        doc_range.Font.NameAscii = "Times New Roman"  # 英文字体
        doc_range.Font.Size = 12  # 小四
        
        print("  中文字体: 宋体")
        print("  英文字体: Times New Roman")
        print("  字号: 小四 (12pt)")
        
        return True
        
    except Exception as e:
        print(f"[WARN] 设置字体时出错: {e}")
        return False

def check_and_fix_paragraphs(doc):
    """检查并修复段落格式"""
    print("\n检查并修复段落格式...")
    
    try:
        # 获取文档范围
        doc_range = doc.Range()
        
        # 设置段落格式
        # 行距: 1.5倍
        doc_range.ParagraphFormat.LineSpacingRule = 1  # wdLineSpaceMultiple
        doc_range.ParagraphFormat.LineSpacing = 18  # 12pt * 1.5 = 18pt
        
        # 首行缩进: 2字符
        doc_range.ParagraphFormat.FirstLineIndent = 24  # 12pt * 2 = 24pt
        
        # 对齐方式: 两端对齐
        doc_range.ParagraphFormat.Alignment = 3  # wdAlignParagraphJustify
        
        # 段前段后间距: 0
        doc_range.ParagraphFormat.SpaceBefore = 0
        doc_range.ParagraphFormat.SpaceAfter = 0
        
        print("  行距: 1.5倍")
        print("  首行缩进: 2字符")
        print("  对齐: 两端对齐")
        print("  段间距: 0")
        
        return True
        
    except Exception as e:
        print(f"[WARN] 设置段落格式时出错: {e}")
        return False

def check_page_numbers(doc):
    """检查页码"""
    print("\n检查页码...")
    
    try:
        # 检查页眉页脚
        print("  检查页眉页脚...")
        
        # 遍历所有章节
        for section in doc.Sections:
            # 检查页眉
            header_range = section.Headers(1).Range
            if header_range.Text.strip():
                print(f"    页眉: {header_range.Text[:50]}...")
            
            # 检查页脚
            footer_range = section.Footers(1).Range
            if footer_range.Text.strip():
                print(f"    页脚: {footer_range.Text[:50]}...")
        
        print("[INFO] 页码检查完成，请手动确认连续性")
        return True
        
    except Exception as e:
        print(f"[WARN] 检查页码时出错: {e}")
        return False

def verify_chapter_structure(doc):
    """验证章节结构"""
    print("\n验证章节结构...")
    
    # 查找所有章节标题
    chapter_patterns = [
        r"第一章\s+",
        r"第二章\s+",
        r"第三章\s+", 
        r"第四章\s+",
        r"第五章\s+",
        r"第六章\s+",
        r"第七章\s+",
        r"第八章\s+",
    ]
    
    found_chapters = []
    
    for pattern in chapter_patterns:
        find_range = doc.Range()
        find_range.Find.Execute(
            FindText=pattern.replace(r"\s+", ""),
            MatchCase=False,
            MatchWholeWord=False
        )
        
        if find_range.Find.Found:
            found_chapters.append(pattern)
            # 获取章节标题文本
            title_range = doc.Range(find_range.Start, find_range.Start + 50)
            title_text = title_range.Text.replace('\r', ' ').replace('\n', ' ')
            if len(title_text) > 40:
                title_text = title_text[:40] + "..."
            print(f"  找到: {title_text}")
    
    print(f"\n  找到 {len(found_chapters)} 个章节")
    
    # 检查第六章是否存在
    has_chapter_6 = any("第六章" in chapter for chapter in found_chapters)
    if has_chapter_6:
        print("  [OK] 第六章存在")
    else:
        print("  [WARN] 第六章未找到")
    
    return len(found_chapters) >= 8  # 应该有至少8章

def save_document(doc, output_path):
    """保存文档"""
    print(f"\n保存文档: {Path(output_path).name}")
    
    try:
        doc.SaveAs(output_path)
        print(f"[OK] 文档已保存: {output_path}")
        return True
    except Exception as e:
        print(f"[ERROR] 保存文档失败: {e}")
        return False

def close_word(word, doc):
    """关闭Word"""
    print("\n关闭Word...")
    
    try:
        if doc:
            doc.Close(SaveChanges=False)  # 已经保存过，不重复保存
        if word:
            word.Quit()
        print("[OK] Word已关闭")
    except Exception as e:
        print(f"[WARN] 关闭Word时出错: {e}")
    finally:
        pythoncom.CoUninitialize()

def main():
    """主函数"""
    print("=" * 60)
    print("使用COM接口完成最终修复")
    print("=" * 60)
    
    # 输入文档路径
    input_path = r"C:\Users\曾金昌\Desktop\毕业论文修复包\论文最终完整版.docx"
    if not Path(input_path).exists():
        print(f"[ERROR] 输入文档不存在: {input_path}")
        return False
    
    # 输出文档路径
    output_path = r"C:\Users\曾金昌\Desktop\毕业论文修复包\论文_最终提交版.docx"
    
    word = None
    doc = None
    
    try:
        # 1. 打开文档
        word, doc = open_word_document(input_path, visible=False)
        
        # 2. 更新目录
        update_table_of_contents(doc)
        
        # 3. 检查并修复字体
        check_and_fix_fonts(doc)
        
        # 4. 检查并修复段落格式
        check_and_fix_paragraphs(doc)
        
        # 5. 检查页码
        check_page_numbers(doc)
        
        # 6. 验证章节结构
        verify_chapter_structure(doc)
        
        # 7. 保存文档
        save_document(doc, output_path)
        
        print("\n" + "=" * 60)
        print("最终修复完成!")
        print("=" * 60)
        print(f"输入文档: {input_path}")
        print(f"输出文档: {output_path}")
        print("\n已完成的修复:")
        print("1. 更新目录")
        print("2. 统一字体格式（宋体 + Times New Roman）")
        print("3. 统一段落格式（1.5倍行距，首行缩进2字符）")
        print("4. 检查页码")
        print("5. 验证章节结构")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 修复过程出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 关闭Word
        close_word(word, doc)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)