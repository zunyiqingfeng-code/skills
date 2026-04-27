#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
基础论文生成示例
==========================
演示如何使用论文工作流系统生成基础论文
"""

import os
import sys
import json

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scripts_dir = os.path.join(project_root, "scripts")
sys.path.insert(0, scripts_dir)

try:
    from thesis_writer import create_thesis_from_dict
    print("✓ 模块导入成功")
except ImportError as e:
    print(f"✗ 模块导入失败: {e}")
    sys.exit(1)

def main():
    """主函数"""
    print("=" * 60)
    print("基础论文生成示例")
    print("=" * 60)
    
    # 论文内容数据
    content = {
        "title": "圆锥直齿轮参数化建模系统的设计与实现",
        "author": "曾金昌",
        "major": "机械工程",
        "advisor": "王教授",
        "school": "福建技术师范学院",
        "year": "2026",
        "abstract_zh": "本文研究了圆锥直齿轮参数化建模系统的设计与实现。通过分析齿轮设计的基本原理和数学模型，基于SolidWorks二次开发技术，实现了齿轮参数化建模系统。系统支持齿轮参数输入、三维模型自动生成、干涉检查和工程图输出等功能。实验结果表明，该系统能够有效提高齿轮设计效率，减少设计错误，具有重要的工程应用价值。",
        "keywords_zh": ["圆锥齿轮", "参数化建模", "SolidWorks", "二次开发", "CAD"],
        "abstract_en": "This paper studies the design and implementation of a parametric modeling system for straight bevel gears. By analyzing the basic principles and mathematical models of gear design, and based on SolidWorks secondary development technology, a parametric modeling system for gears is implemented. The system supports functions such as gear parameter input, automatic 3D model generation, interference checking, and engineering drawing output. Experimental results show that the system can effectively improve gear design efficiency, reduce design errors, and has important engineering application value.",
        "keywords_en": ["bevel gear", "parametric modeling", "SolidWorks", "secondary development", "CAD"],
        "chapters": [
            {
                "title": "第一章 绪论",
                "sections": [
                    {
                        "title": "1.1 研究背景与意义",
                        "content": "齿轮作为机械传动系统的重要组成部分，其设计质量直接影响机械设备的性能和寿命。传统的齿轮设计方法存在效率低、易出错等问题，参数化建模技术为解决这些问题提供了有效途径。",
                        "subsections": []
                    },
                    {
                        "title": "1.2 国内外研究现状",
                        "content": "国内外学者在齿轮参数化建模方面开展了大量研究。国内研究主要集中在基于UG、Pro/E等软件的二次开发，国外研究则更加注重算法优化和标准化建设。",
                        "subsections": []
                    },
                    {
                        "title": "1.3 本文主要研究内容",
                        "content": "本文主要研究内容包括：1) 圆锥直齿轮参数化建模系统的需求分析；2) 系统总体架构设计；3) 关键模块实现；4) 系统测试与验证。",
                        "subsections": []
                    }
                ]
            },
            {
                "title": "第二章 相关技术基础",
                "sections": [
                    {
                        "title": "2.1 齿轮设计基本原理",
                        "content": "齿轮设计涉及齿形曲线、模数、压力角、齿数等多个参数。圆锥齿轮的齿形设计需要考虑节锥角、齿顶角、齿根角等特殊参数。",
                        "subsections": []
                    },
                    {
                        "title": "2.2 SolidWorks二次开发技术",
                        "content": "SolidWorks提供COM接口支持二次开发，可以通过Python、VB、C#等编程语言进行自动化操作，实现参数化建模和批量处理。",
                        "subsections": []
                    }
                ]
            }
        ],
        "references": [
            "[1] 吴宗泽, 罗圣国. 机械设计手册（第五版）[M]. 北京: 机械工业出版社, 2010.",
            "[2] 濮良贵, 纪名刚. 机械设计（第十版）[M]. 北京: 高等教育出版社, 2019.",
            "[3] 张铁山, 王大中. 基于SolidWorks的齿轮参数化设计[J]. 机械设计与制造, 2018(5): 45-48.",
            "[4] Li, W., Zhang, H. Parametric Modeling of Bevel Gears Using Python[J]. Journal of Mechanical Engineering, 2020, 56(3): 123-131.",
            "[5] Smith, J. CAD Automation Techniques[M]. New York: Springer, 2019."
        ]
    }
    
    # 生成论文
    print("正在生成论文...")
    output_path = os.path.join(os.path.expanduser("~"), "Desktop", "示例论文_基础版.docx")
    result = create_thesis_from_dict(content, output_path)
    
    if result["success"]:
        print(f"\n✅ 论文生成成功!")
        print(f"   文件路径: {result['path']}")
        print(f"\n使用说明:")
        print(f"   - 用Word打开文档查看完整内容")
        print(f"   - Ctrl+点击目录中的条目可以跳转到对应章节")
        print(f"   - 右键目录 → 更新域 → 更新整个目录（内容修改后使用）")
        
        # 保存内容数据为JSON文件
        json_path = os.path.join(os.path.expanduser("~"), "Desktop", "论文内容数据.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
        print(f"   - 内容数据已保存到: {json_path}")
    else:
        print(f"\n❌ 论文生成失败:")
        print(f"   错误: {result.get('error', '未知错误')}")
        if "trace" in result:
            print(f"   跟踪信息: {result['trace']}")

if __name__ == "__main__":
    main()