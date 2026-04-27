#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动修复第六章格式问题
"""

import os
import sys
import re
from pathlib import Path
import win32com.client
import pythoncom

def find_chapter_6_range(doc):
    """查找第六章的范围"""
    print("查找第六章范围...")
    
    # 搜索第六章标题
    find_range = doc.Range()
    find_range.Find.Execute(
        FindText="第六章",
        MatchCase=False,
        MatchWholeWord=False
    )
    
    if not find_range.Find.Found:
        print("[ERROR] 未找到第六章标题")
        return None
    
    # 找到第六章开始位置
    chapter_start = find_range.Start
    
    print(f"找到第六章开始位置: {chapter_start}")
    
    # 查找第七章或结论的开始位置
    next_chapter_keywords = ["第七章", "结论", "参考文献", "致谢", "附录"]
    chapter_end = doc.Range().End
    
    for keyword in next_chapter_keywords:
        find_range = doc.Range(chapter_start, doc.Range().End)
        find_range.Find.Execute(
            FindText=keyword,
            MatchCase=False,
            MatchWholeWord=False
        )
        
        if find_range.Find.Found:
            # 找到下一个章节，第六章结束在这个章节开始之前
            chapter_end = find_range.Start
            print(f"找到下一个章节 '{keyword}'，位置: {chapter_end}")
            break
    
    # 创建第六章范围
    chapter_range = doc.Range(chapter_start, chapter_end)
    
    # 获取文本预览
    text_preview = chapter_range.Text[:200].replace('\r', ' ').replace('\n', ' ')
    if len(text_preview) > 100:
        text_preview = text_preview[:100] + "..."
    
    print(f"第六章范围: {chapter_start} - {chapter_end}")
    print(f"文本预览: {text_preview}")
    
    return chapter_range

def apply_font_formatting(range_obj):
    """应用字体格式"""
    print("应用字体格式...")
    
    # 设置中文字体
    try:
        range_obj.Font.Name = "宋体"
        print("  中文: 宋体")
    except:
        print("  [WARN] 无法设置中文字体")
    
    # 设置英文字体
    try:
        range_obj.Font.NameAscii = "Times New Roman"
        print("  英文: Times New Roman")
    except:
        print("  [WARN] 无法设置英文字体")
    
    # 设置字号
    try:
        range_obj.Font.Size = 12  # 小四
        print("  字号: 小四 (12pt)")
    except:
        print("  [WARN] 无法设置字号")

def apply_paragraph_formatting(range_obj):
    """应用段落格式"""
    print("应用段落格式...")
    
    try:
        # 设置行距
        range_obj.ParagraphFormat.LineSpacingRule = 1  # wdLineSpaceMultiple
        range_obj.ParagraphFormat.LineSpacing = 18  # 1.5倍行距 (12pt * 1.5 = 18pt)
        print("  行距: 1.5倍")
    except:
        print("  [WARN] 无法设置行距")
    
    try:
        # 设置首行缩进
        range_obj.ParagraphFormat.FirstLineIndent = 24  # 2字符 (12pt * 2 = 24pt)
        print("  首行缩进: 2字符")
    except:
        print("  [WARN] 无法设置首行缩进")
    
    try:
        # 设置对齐方式
        range_obj.ParagraphFormat.Alignment = 3  # wdAlignParagraphJustify
        print("  对齐: 两端对齐")
    except:
        print("  [WARN] 无法设置对齐方式")
    
    try:
        # 设置段前段后间距
        range_obj.ParagraphFormat.SpaceBefore = 0
        range_obj.ParagraphFormat.SpaceAfter = 0
        print("  段前段后: 0行")
    except:
        print("  [WARN] 无法设置段间距")

def fix_title_styles(range_obj, doc):
    """修复标题样式"""
    print("修复标题样式...")
    
    # 定义标题样式映射
    title_patterns = [
        (r'第六章\s+.*', ["标题1", "Heading 1", "标题 1"]),  # 一级标题
        (r'6\.1\s+.*', ["标题2", "Heading 2", "标题 2"]),    # 二级标题
        (r'6\.2\s+.*', ["标题2", "Heading 2", "标题 2"]),
        (r'6\.3\s+.*', ["标题2", "Heading 2", "标题 2"]),
        (r'6\.4\s+.*', ["标题2", "Heading 2", "标题 2"]),
        (r'6\.5\s+.*', ["标题2", "Heading 2", "标题 2"]),
        (r'6\.2\.1\s+.*', ["标题3", "Heading 3", "标题 3"]), # 三级标题
        (r'6\.2\.2\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.2\.3\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.3\.1\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.3\.2\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.3\.3\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.4\.1\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.4\.2\s+.*', ["标题3", "Heading 3", "标题 3"]),
        (r'6\.4\.3\s+.*', ["标题3", "Heading 3", "标题 3"]),
    ]
    
    # 遍历第六章中的所有段落
    for i in range(range_obj.Paragraphs.Count):
        para = range_obj.Paragraphs(i + 1)
        text = para.Range.Text.strip()
        
        # 检查是否匹配任何标题模式
        for pattern, style_names in title_patterns:
            if re.match(pattern, text):
                applied = False
                # 尝试不同的样式名称
                for style_name in style_names:
                    try:
                        # 应用标题样式
                        para.Style = doc.Styles(style_name)
                        print(f"  应用样式 '{style_name}': {text[:50]}...")
                        applied = True
                        break
                    except:
                        continue
                
                if not applied:
                    print(f"  [WARN] 无法应用任何样式到: {text[:50]}...")
                break

def fix_chapter_6_format():
    """修复第六章格式"""
    print("=" * 60)
    print("自动修复第六章格式")
    print("=" * 60)
    
    # 文档路径
    doc_path = r"C:\Users\曾金昌\Desktop\毕业论文修复包\论文最终版.docx"
    if not Path(doc_path).exists():
        print(f"[ERROR] 文档不存在: {doc_path}")
        return False
    
    # 输出路径
    output_path = r"C:\Users\曾金昌\Desktop\毕业论文修复包\论文最终版_第六章格式修复.docx"
    
    # 初始化COM
    pythoncom.CoInitialize()
    
    try:
        # 创建Word应用
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        
        # 打开文档
        print(f"打开文档: {Path(doc_path).name}")
        doc = word.Documents.Open(doc_path)
        
        # 查找第六章范围
        chapter_range = find_chapter_6_range(doc)
        if not chapter_range:
            print("[ERROR] 无法找到第六章范围")
            doc.Close()
            word.Quit()
            return False
        
        # 应用格式修复
        print("\n开始修复格式...")
        
        # 1. 应用字体格式
        apply_font_formatting(chapter_range)
        
        # 2. 应用段落格式
        apply_paragraph_formatting(chapter_range)
        
        # 3. 修复标题样式
        fix_title_styles(chapter_range, doc)
        
        # 保存文档
        print(f"\n保存文档: {output_path}")
        doc.SaveAs(output_path)
        doc.Close()
        
        print(f"\n[SUCCESS] 第六章格式修复完成!")
        print(f"修复后的文档: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 修复过程出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 清理COM
        try:
            word.Quit()
        except:
            pass
        pythoncom.CoUninitialize()

def main():
    """主函数"""
    print("第六章格式自动修复工具")
    print("版本: 1.0")
    
    success = fix_chapter_6_format()
    
    if success:
        print("\n[注意] 修复已完成，请检查:")
        print("1. 打开修复后的文档检查格式")
        print("2. 更新目录（按F9）")
        print("3. 检查其他章节格式是否受影响")
    else:
        print("\n[ERROR] 自动修复失败")
        print("请参考'第六章格式修复指南.md'手动修复")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)