#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复脚本中的Unicode字符，替换为ASCII兼容的标记
"""

import os
import re
import glob

def fix_file(filepath):
    """修复单个文件中的Unicode字符"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换Unicode字符
    replacements = {
        '[OK]': '[OK]',
        '[FAIL]': '[FAIL]',
        '[WARN]': '[WARN]',
        '[PASS]': '[PASS]',
        '[ERROR]': '[ERROR]'
    }
    
    old_content = content
    for unicode_char, ascii_replacement in replacements.items():
        content = content.replace(unicode_char, ascii_replacement)
    
    if content != old_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"已修复: {os.path.basename(filepath)}")
        return True
    return False

def main():
    """主函数"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    py_files = glob.glob(os.path.join(script_dir, "*.py"))
    
    print(f"扫描 {len(py_files)} 个Python文件...")
    
    fixed_count = 0
    for filepath in py_files:
        if fix_file(filepath):
            fixed_count += 1
    
    print(f"完成! 修复了 {fixed_count} 个文件")

if __name__ == "__main__":
    main()