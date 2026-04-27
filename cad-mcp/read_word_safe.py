#!/usr/bin/env python3
"""
安全读取 Word 文档内容（处理编码问题）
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

def safe_print(text, max_length=500):
    """安全打印，避免编码问题"""
    try:
        # 尝试用GBK编码，忽略错误
        encoded = text.encode('gbk', errors='ignore').decode('gbk', errors='ignore')
        if len(encoded) > max_length:
            return encoded[:max_length] + "..."
        return encoded
    except:
        # 如果失败，使用ASCII
        ascii_text = text.encode('ascii', errors='ignore').decode('ascii')
        if len(ascii_text) > max_length:
            return ascii_text[:max_length] + "..."
        return ascii_text

# 要读取的文件
word_files = [
    r"C:\Users\曾金昌\Desktop\CAD建模\任务书.docx",
    r"C:\Users\曾金昌\Desktop\CAD建模\云谷三路科技研发接待中心项目1.docx"
]

output_dir = r"C:\Users\曾金昌\Desktop\CAD建模\converted"
os.makedirs(output_dir, exist_ok=True)

for word_file in word_files:
    if os.path.exists(word_file):
        filename = os.path.basename(word_file)
        print(f"\n处理文件: {filename}")
        print(f"文件大小: {os.path.getsize(word_file)} 字节")
        
        content = read_word_doc(word_file)
        
        # 保存到文本文件
        output_file = os.path.join(output_dir, f"{os.path.splitext(filename)[0]}.txt")
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"已保存到: {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")
        
        # 打印预览
        print("内容预览:")
        print(safe_print(content, 800))
        print(f"总长度: {len(content)} 字符")
    else:
        print(f"文件不存在: {word_file}")

print("\n处理完成")