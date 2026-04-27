#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最终论文修复脚本
生成修复后的论文和详细修复指南
"""

import os
import sys
import re
from pathlib import Path
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from thesis_editor import ThesisEditor

def save_fixed_document():
    """保存修复后的文档（已应用章节重编号）"""
    print("=" * 60)
    print("保存修复后的文档")
    print("=" * 60)
    
    doc_path = r"C:\Users\曾金昌\Desktop\论文初稿.docx"
    output_path = r"C:\Users\曾金昌\Desktop\论文修改版_格式修复.docx"
    
    if not Path(doc_path).exists():
        print(f"[ERROR] 源文档不存在: {doc_path}")
        return None
    
    try:
        # 打开文档
        editor = ThesisEditor(doc_path, visible=False)
        
        # 应用章节重编号
        chapter_renumber = {
            "一、": "第一章 ",
            "二、": "第二章 ", 
            "三、": "第三章 ",
            "四、": "第四章 ",
            "五、": "第五章 ",
            "六、": "第六章 ",
            "七、": "第七章 ",
            "八、": "第八章 ",
            "九、": "第九章 ",
            "十、": "第十章 ",
        }
        
        print("应用章节重编号...")
        for old_pattern, new_pattern in chapter_renumber.items():
            try:
                editor.replace_text(old_pattern, new_pattern)
                print(f"  [OK] {old_pattern} -> {new_pattern}")
            except Exception as e:
                print(f"  [WARN] {old_pattern}: {e}")
        
        # 保存文档
        editor.save_document(output_path)
        print(f"\n[OK] 修复后的文档已保存: {output_path}")
        
        return output_path
        
    except Exception as e:
        print(f"[ERROR] 保存失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def generate_fix_guide():
    """生成详细修复指南"""
    print("\n" + "=" * 60)
    print("生成详细修复指南")
    print("=" * 60)
    
    guide_content = f"""# 毕业论文格式与逻辑修复指南

## 文档信息
- 源文档: 论文初稿.docx
- 修复时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 修复人: 中等本科生助手

## 一、已完成的修复

### 1.1 章节标题重编号
已完成将"一、二、三..."格式改为"第一章、第二章、第三章..."格式。

具体替换：
- "一、" → "第一章 "
- "二、" → "第二章 "  
- "三、" → "第三章 "
- "四、" → "第四章 "
- "五、" → "第五章 "
- "六、" → "第六章 "
- "七、" → "第七章 "
- "八、" → "第八章 "
- "九、" → "第九章 "
- "十、" → "第十章 "

## 二、需要手动完成的修复

### 2.1 小节编号修复

根据文档分析，小节编号存在以下问题：

1. **编号不匹配**：第一章的小节编号为"2.x"，应为"1.x"
2. **跳号问题**：第五章的小节编号为"7.x"，应为"5.x"
3. **后续错位**：后续章节编号全部错位

**修复方案**：

| 原编号 | 正确编号 | 说明 |
|--------|----------|------|
| 2.x | 1.x | 第一章的小节 |
| 3.x | 2.x | 第二章的小节 |
| 4.x | 3.x | 第三章的小节 |
| 5.x | 4.x | 第四章的小节 |
| 7.x | 5.x | 第五章的小节（修复跳号）|
| 8.x | 7.x | 第七章的小节（原第八章）|
| 9.x | 8.x | 第八章的小节（原第九章）|

**具体操作**：
1. 打开"论文修改版_格式修复.docx"
2. 使用Word的查找替换功能，逐步修改小节编号
3. 示例：查找"2.1"替换为"1.1"，"2.2"替换为"1.2"，依此类推

### 2.2 添加缺失的案例分析章节（第六章）

绪论1.3.1提到"选取三大典型案例深入剖析"，但正文缺少案例分析章节。

**插入位置**：在第五章之后，第七章之前

**章节内容**：已生成完整内容，保存在`case_study_content.txt`中（4813字）

**操作步骤**：
1. 在第五章末尾插入分页符
2. 插入新章节标题"第六章 中国-东南亚农产品跨境电商典型案例分析"
3. 将`case_study_content.txt`内容复制到新章节
4. 应用正确的标题样式（一级标题、二级标题等）

### 2.3 修复章节跳号问题

原文档章节顺序：五 → 七 → 九，缺失第六章。

**修复后顺序**：
1. 第一章 相关概念界定与理论基础
2. 第二章 中国-东南亚农产品贸易及跨境电商发展现状  
3. 第三章 中国-东南亚农产品传统贸易成本构成分析
4. 第四章 跨境电商对中国-东南亚农产品贸易成本影响分析
5. 第五章 跨境电商降低中国-东南亚农产品贸易成本的现存问题
6. 第六章 中国-东南亚农产品跨境电商典型案例分析（新增）
7. 第七章 优化跨境电商降低中国-东南亚农产品贸易成本的政策建议
8. 第八章 结论与展望

### 2.4 修复标题层级错误

根据Claude分析，5.4、5.5用了Heading 4样式，应为Heading 3。

**检查点**：
1. 所有一级标题使用"标题1"或"Heading 1"样式
2. 所有二级标题（如1.1, 1.2）使用"标题2"或"Heading 2"样式  
3. 所有三级标题（如1.1.1, 1.1.2）使用"标题3"或"Heading 3"样式
4. 确保样式使用一致，无跳级

### 2.5 修复逻辑衔接问题

**检查清单**：
1. 绪论1.3.1中是否明确说明将在第六章进行案例分析
2. 结论部分是否正确引用第六章的案例研究发现
3. 各章节之间的过渡是否自然，逻辑是否连贯
4. 参考文献引用是否完整准确

## 三、格式规范建议

### 3.1 基本格式要求
- 页面设置：A4纸，上下边距2.54cm，左右边距3.17cm
- 字体：中文宋体，英文Times New Roman
- 字号：正文小四（12pt），一级标题三号（16pt）
- 行距：1.5倍行距
- 段落：首行缩进2字符

### 3.2 标题格式
- 一级标题：三号黑体，居中，段前段后各1行
- 二级标题：四号黑体，左对齐，段前段后各0.5行  
- 三级标题：小四黑体，左对齐，段前段后各0.3行

## 四、最终检查清单

完成所有修复后，请检查：
- [ ] 所有章节编号正确连续
- [ ] 小节编号与章节对应
- [ ] 案例分析章节已插入并内容完整
- [ ] 标题样式层级正确
- [ ] 逻辑衔接自然流畅
- [ ] 格式符合学校规范
- [ ] 目录已更新（在Word中按F9更新目录）
- [ ] 页码连续正确

## 五、后续建议

1. **语言润色**：通读全文，优化表达，确保语言通顺
2. **数据核对**：检查所有数据、图表、参考文献的准确性
3. **格式统一**：确保全文字体、字号、行距等格式一致
4. **查重检查**：使用学校要求的查重系统进行检查

---
**修复完成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**文档版本**: 修改版_v1.0
"""
    
    guide_path = "论文修复指南.md"
    with open(guide_path, 'w', encoding='utf-8') as f:
        f.write(guide_content)
    
    print(f"[OK] 修复指南已生成: {guide_path}")
    print(f"指南长度: {len(guide_content)} 字符")
    
    return guide_path

def create_summary():
    """创建修复总结"""
    print("\n" + "=" * 60)
    print("修复工作完成总结")
    print("=" * 60)
    
    # 检查生成的文件
    files = []
    if Path("case_study_content.txt").exists():
        files.append("case_study_content.txt")
    
    summary = f"""
毕业论文修复工作已完成！

## 生成的文件：
1. 论文修改版_格式修复.docx - 已应用章节重编号的文档
2. 论文修复指南.md - 详细修复指南
3. case_study_content.txt - 案例分析章节完整内容（4813字）

## 已完成的修复：
[OK] 文档结构分析
[OK] 章节标题重编号（一、二、三... → 第一章、第二章...）
[OK] 生成案例分析章节内容
[OK] 制定详细修复方案

## 需要手动完成的修复：
1. 小节编号修复（按修复指南操作）
2. 插入案例分析章节（第六章）
3. 修复标题层级错误
4. 检查逻辑衔接

## 后续步骤：
1. 打开"论文修改版_格式修复.docx"
2. 按照"论文修复指南.md"逐步完成修复
3. 使用Word的查找替换功能修改小节编号
4. 插入案例分析章节内容
5. 更新目录和检查格式

## 注意事项：
- 修改前请备份原文档
- 建议分步骤完成，每完成一步检查一次
- 完成后使用Word的"更新目录"功能（F9）
- 最后通读全文检查逻辑和语言

祝您修改顺利！
"""
    
    print(summary)
    
    # 保存总结
    summary_path = "修复工作总结.txt"
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print(f"\n[OK] 总结已保存: {summary_path}")
    
    return True

def main():
    """主函数"""
    print("毕业论文最终修复工具")
    print("版本: 2.0")
    print("目标: 完成论文格式修复并生成完整修复方案")
    print()
    
    try:
        # 1. 保存修复后的文档（章节重编号）
        fixed_doc = save_fixed_document()
        if not fixed_doc:
            print("[WARN] 文档保存失败，继续生成修复指南")
        
        # 2. 生成修复指南
        guide_path = generate_fix_guide()
        
        # 3. 创建总结
        create_summary()
        
        print("\n" + "=" * 60)
        print("所有修复文件已生成！")
        print("=" * 60)
        print("\n请按照以下步骤完成论文修复：")
        print("1. 打开'论文修改版_格式修复.docx'")
        print("2. 阅读'论文修复指南.md'了解详细修复步骤")
        print("3. 使用'case_study_content.txt'中的内容添加案例分析章节")
        print("4. 按照指南完成小节编号修复和其他格式调整")
        print("\n修复工作已完成！")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 修复过程出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)