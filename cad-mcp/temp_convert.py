#!/usr/bin/env python3
"""
转换 Word 文档为 Markdown
"""

import sys
import os

# 添加 markitdown-converter 技能路径
skill_dir = r"C:\Users\曾金昌\.claude\skills\markitdown-converter"
sys.path.insert(0, os.path.join(skill_dir, "scripts"))

try:
    from markitdown_wrapper import convert_file
    print("导入成功")
except ImportError as e:
    print(f"导入失败: {e}")
    print("尝试安装依赖...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "markitdown"], check=False)
    # 重新尝试导入
    try:
        from markitdown_wrapper import convert_file
        print("导入成功")
    except ImportError as e2:
        print(f"仍然失败: {e2}")
        sys.exit(1)

# 要转换的文件
word_files = [
    r"C:\Users\曾金昌\Desktop\CAD建模\任务书.docx",
    r"C:\Users\曾金昌\Desktop\CAD建模\云谷三路科技研发接待中心项目1.docx"
]

output_dir = r"C:\Users\曾金昌\Desktop\CAD建模\converted"
os.makedirs(output_dir, exist_ok=True)

for word_file in word_files:
    if os.path.exists(word_file):
        print(f"转换: {word_file}")
        try:
            # 生成输出文件名
            base_name = os.path.splitext(os.path.basename(word_file))[0]
            output_file = os.path.join(output_dir, f"{base_name}.md")
            
            # 转换文件
            result = convert_file(word_file, output_path=output_file)
            print(f"  成功: {output_file}")
            print(f"  内容长度: {len(result.text) if hasattr(result, 'text') else 'N/A'} 字符")
        except Exception as e:
            print(f"  失败: {e}")
    else:
        print(f"文件不存在: {word_file}")

print("\n转换完成")