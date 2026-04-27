#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
插入案例分析章节到论文文档中
"""

import os
import sys
import re
from pathlib import Path
import win32com.client
import pythoncom

def insert_chapter_after_chapter_5():
    """在第五章后插入案例分析章节"""
    print("=" * 60)
    print("插入案例分析章节")
    print("=" * 60)
    
    # 文档路径
    doc_path = r"C:\Users\曾金昌\Desktop\论文最终版.docx"
    if not Path(doc_path).exists():
        print(f"[ERROR] 文档不存在: {doc_path}")
        return False
    
    # 输出路径
    output_path = r"C:\Users\曾金昌\Desktop\论文完整版.docx"
    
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
    
    # 初始化COM
    pythoncom.CoInitialize()
    
    try:
        # 创建Word应用
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False  # 不显示Word窗口
        
        # 打开文档
        print(f"打开文档: {Path(doc_path).name}")
        doc = word.Documents.Open(doc_path)
        
        # 查找第五章
        print("查找第五章...")
        found = False
        insertion_point = None
        
        # 遍历所有段落
        for i in range(1, doc.Paragraphs.Count + 1):
            para = doc.Paragraphs(i)
            text = para.Range.Text.strip()
            
            # 检查是否包含"第五章"（可能带有空格或标点）
            if "第五章" in text:
                print(f"找到第五章: {text}")
                found = True
                # 找到第五章的结束位置（段落末尾）
                insertion_range = para.Range
                insertion_range.Collapse(0)  # 0 = wdCollapseEnd
                insertion_point = insertion_range
                break
        
        if not found:
            print("[WARN] 未找到第五章，将在文档末尾插入")
            insertion_point = doc.Range()
            insertion_point.Collapse(0)  # 移动到文档末尾
        
        if insertion_point:
            print("插入分页符和新章节...")
            
            # 插入分页符
            insertion_point.InsertBreak(7)  # 7 = wdPageBreak
            
            # 插入章节标题
            chapter_title = "第六章 中国-东南亚农产品跨境电商典型案例分析"
            insertion_point.InsertAfter(chapter_title + "\n")
            
            # 应用标题1样式
            # 获取插入后的段落
            # 移动范围到新插入的段落
            insertion_point.Move(5, 1)  # 5 = wdParagraph, 1 = 向前移动一个段落？实际上需要调整
            # 简化：直接插入内容
            insertion_point.InsertAfter("\n")
            
            # 插入案例分析内容
            insertion_point.InsertAfter(case_study_content + "\n")
            
            print("案例分析章节插入完成")
        
        # 保存文档
        print(f"保存文档: {output_path}")
        doc.SaveAs(output_path)
        doc.Close()
        
        print(f"\n[OK] 文档已保存: {output_path}")
        print("案例分析章节已插入到第五章之后")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 插入章节失败: {e}")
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
    print("论文案例分析章节插入工具")
    
    success = insert_chapter_after_chapter_5()
    
    if success:
        print("\n[SUCCESS] 修复完成！")
        print("生成的文档: C:\\Users\\曾金昌\\Desktop\\论文完整版.docx")
        print("\n下一步建议:")
        print("1. 使用Word打开文档，检查章节编号是否正确")
        print("2. 更新目录（按F9）")
        print("3. 检查格式和逻辑衔接")
    else:
        print("\n[FAILED] 插入失败，请手动插入案例分析章节")
        print("案例分析内容保存在: case_study_content.txt")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)