#!/usr/bin/env python3
"""
读取 Word 文档内容
"""

import sys
import os
from docx import Document

def read_word_doc(filepath):
    """读取Word文档内容"""
    try:
        doc = Document(filepath)
        text = []
        
        # 读取段落
        for para in doc.paragraphs:
            if para.text.strip():
                text.append(para.text.strip())
        
        # 读取表格
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text.append(" | ".join(row_text))
        
        return "\n".join(text)
    except Exception as e:
        return f"读取失败: {e}"

# 要读取的文件
word_files = [
    r"C:\Users\曾金昌\Desktop\CAD建模\任务书.docx",
    r"C:\Users\曾金昌\Desktop\CAD建模\云谷三路科技研发接待中心项目1.docx"
]

for word_file in word_files:
    if os.path.exists(word_file):
        print(f"=== {os.path.basename(word_file)} ===")
        print(f"文件大小: {os.path.getsize(word_file)} 字节")
        content = read_word_doc(word_file)
        print(f"内容预览 (前1000字符):")
        print(content[:1000] if len(content) > 1000 else content)
        print(f"总长度: {len(content)} 字符")
        print("=" * 60 + "\n")
    else:
        print(f"文件不存在: {word_file}")