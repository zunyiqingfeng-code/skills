#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智能内容生成示例
==========================
演示如何使用内容生成器生成论文内容框架
"""

import os
import sys
import json

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scripts_dir = os.path.join(project_root, "scripts")
sys.path.insert(0, scripts_dir)

try:
    from content_generator import ContentGenerator, generate_thesis_framework
    print("✓ 模块导入成功")
except ImportError as e:
    print(f"✗ 模块导入失败: {e}")
    sys.exit(1)

def main():
    """主函数"""
    print("=" * 60)
    print("智能内容生成示例")
    print("=" * 60)
    
    # 创建内容生成器
    print("\n1. 创建内容生成器")
    print("-" * 40)
    
    field = input("请输入研究领域 (默认: 计算机): ").strip() or "计算机"
    generator = ContentGenerator(field=field)
    print(f"✓ 内容生成器创建成功 (研究领域: {field})")
    
    # 生成摘要
    print("\n2. 生成摘要")
    print("-" * 40)
    
    topic = input("请输入研究主题 (默认: 深度学习): ").strip() or "深度学习"
    
    # 生成中文摘要
    abstract_zh = generator.generate_abstract(topic, language="zh")
    print(f"\n中文摘要:")
    print("-" * 60)
    print(abstract_zh['content'])
    print("-" * 60)
    
    # 生成英文摘要
    abstract_en = generator.generate_abstract(topic, language="en")
    print(f"\n英文摘要:")
    print("-" * 60)
    print(abstract_en['content'])
    print("-" * 60)
    
    # 生成关键词
    print("\n3. 生成关键词")
    print("-" * 40)
    
    keywords_zh = generator.generate_keywords(topic, count=5)
    keywords_en = [generator._translate_keyword(kw) for kw in keywords_zh]
    
    print(f"中文关键词: {', '.join(keywords_zh)}")
    print(f"英文关键词: {', '.join(keywords_en)}")
    
    # 生成章节框架
    print("\n4. 生成章节框架")
    print("-" * 40)
    
    chapter_count = input("请输入章节数量 (默认: 5): ").strip()
    chapter_count = int(chapter_count) if chapter_count else 5
    
    chapters = generator.generate_thesis_structure(topic, chapter_count=chapter_count)
    
    print(f"\n论文章节结构 (共{len(chapters)}章):")
    for i, chapter in enumerate(chapters, 1):
        print(f"  第{i}章: {chapter['title'].replace('第X章 ', '')}")
        sections = chapter.get('sections', [])
        if sections:
            for section in sections[:3]:  # 显示前3个小节
                print(f"    - {section['title']}")
        if len(sections) > 3:
            print(f"    - ... 共{len(sections)}个小节")
        print()
    
    # 生成参考文献
    print("\n5. 生成参考文献")
    print("-" * 40)
    
    ref_count = input("请输入参考文献数量 (默认: 8): ").strip()
    ref_count = int(ref_count) if ref_count else 8
    
    references = generator.generate_references(topic, count=ref_count)
    
    print(f"\n参考文献 (共{len(references)}篇):")
    for i, ref in enumerate(references, 1):
        print(f"  {ref}")
        if i >= 5:  # 显示前5篇
            print(f"  ... 剩余{len(references)-5}篇")
            break
    
    # 生成完整论文内容
    print("\n6. 生成完整论文内容")
    print("-" * 40)
    
    title = input("请输入论文标题 (默认: 基于深度学习的研究): ").strip() or f"基于{topic}的研究"
    author = input("请输入作者姓名 (默认: 张三): ").strip() or "张三"
    school = input("请输入学校名称 (默认: 某某大学): ").strip() or "某某大学"
    major = input("请输入专业名称 (默认: 计算机科学与技术): ").strip() or "计算机科学与技术"
    
    complete_content = generator.generate_complete_thesis_content(
        title=title,
        author=author,
        school=school,
        major=major,
        advisor="指导教师",
        year="2026"
    )
    
    print(f"\n✓ 完整论文内容生成成功!")
    print(f"  标题: {complete_content['title']}")
    print(f"  作者: {complete_content['author']}")
    print(f"  学校: {complete_content['school']}")
    print(f"  专业: {complete_content['major']}")
    print(f"  章节数: {len(complete_content.get('chapters', []))}")
    print(f"  参考文献数: {len(complete_content.get('references', []))}")
    
    # 保存生成的内容
    save_option = input("\n是否保存生成的内容？(y/n): ").strip().lower()
    
    if save_option == 'y':
        # 保存为JSON文件
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        json_path = os.path.join(desktop, f"论文内容_{title}.json")
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(complete_content, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 内容已保存到: {json_path}")
        
        # 保存摘要和关键词为文本文件
        txt_path = os.path.join(desktop, f"论文摘要_{title}.txt")
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(f"论文标题: {title}\n")
            f.write(f"作者: {author}\n")
            f.write(f"学校: {school}\n")
            f.write(f"专业: {major}\n\n")
            f.write("中文摘要:\n")
            f.write(complete_content['abstract_zh'])
            f.write("\n\n中文关键词:\n")
            f.write(', '.join(complete_content['keywords_zh']))
            f.write("\n\n英文摘要:\n")
            f.write(complete_content['abstract_en'])
            f.write("\n\n英文关键词:\n")
            f.write(', '.join(complete_content['keywords_en']))
        
        print(f"✓ 摘要已保存到: {txt_path}")
    
    print("\n智能内容生成完成！")

if __name__ == "__main__":
    main()