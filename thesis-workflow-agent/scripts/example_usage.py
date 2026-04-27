#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
毕业论文工作流系统使用示例
=========================

这个示例展示了如何使用工作流系统来管理毕业论文的编辑和分析过程。
"""

import os
import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def example_document_analysis():
    """示例1：文档分析工作流"""
    print("=" * 60)
    print("示例1：文档分析工作流")
    print("=" * 60)
    
    from workflow_manager import WorkflowManager
    
    # 1. 创建工作流管理器
    manager = WorkflowManager()
    print("[OK] 工作流管理器创建成功")
    
    # 2. 列出可用工作流
    workflows = manager.list_workflows()
    print(f"\n可用工作流 ({len(workflows)}个):")
    for wf in workflows:
        print(f"  - {wf['name']}: {wf['description']}")
    
    # 3. 执行文档分析工作流
    print("\n执行文档分析工作流...")
    
    # 文档路径（替换为实际文档路径）
    doc_path = r"C:\Users\曾金昌\Desktop\毕业论文_修改版.docx"
    config_path = "../config/formats/fujian_tech_college.json"
    
    if not Path(doc_path).exists():
        print(f"[WARN]  文档不存在: {doc_path}")
        print("使用模拟数据继续示例...")
        # 创建模拟文档路径用于演示
        doc_path = "示例文档.docx"
    
    input_data = {
        "doc_path": doc_path,
        "config_path": config_path,
        "output_dir": "./example_output"
    }
    
    # 执行工作流
    result = manager.execute("document_analysis", input_data)
    
    # 显示结果
    print(f"\n工作流执行结果:")
    print(f"  状态: {result.status.value}")
    print(f"  耗时: {result.duration:.2f}秒")
    print(f"  错误数: {len(result.errors)}")
    print(f"  警告数: {len(result.warnings)}")
    print(f"  输出文件数: {len(result.output_files)}")
    
    if result.output_files:
        print(f"  输出文件:")
        for file_path in result.output_files:
            print(f"    - {Path(file_path).name}")
    
    # 生成报告
    report = manager.generate_report(result, "./example_output/workflow_report.txt")
    print(f"\n[OK] 工作流报告已生成")
    
    return result

def example_custom_workflow():
    """示例2：创建自定义工作流"""
    print("\n" + "=" * 60)
    print("示例2：创建自定义工作流")
    print("=" * 60)
    
    from workflow_manager import WorkflowManager
    
    manager = WorkflowManager()
    
    # 定义自定义工作流步骤
    custom_steps = [
        {
            "name": "analyze_structure",
            "module": "document_analyzer",
            "method": "analyze_document",
            "parameters": {"doc_path": "${doc_path}"},
            "description": "分析文档结构"
        },
        {
            "name": "check_format_compliance",
            "module": "format_checker",
            "method": "check_document_format",
            "parameters": {"doc_path": "${doc_path}", "config_path": "${config_path}"},
            "description": "检查格式合规性"
        },
        {
            "name": "generate_summary",
            "module": "document_analyzer",
            "method": "generate_analysis_report",
            "parameters": {"doc_path": "${doc_path}", "output_path": "${output_dir}/summary.txt"},
            "description": "生成摘要报告"
        }
    ]
    
    # 创建自定义工作流
    success = manager.create_custom_workflow(
        name="my_analysis_workflow",
        steps=custom_steps,
        workflow_type="custom",
        description="我的自定义分析工作流"
    )
    
    if success:
        print("[OK] 自定义工作流创建成功")
        
        # 获取工作流信息
        info = manager.get_workflow_info("my_analysis_workflow")
        print(f"  步骤数: {len(info['steps'])}")
        print(f"  描述: {info['description']}")
        
        # 列出步骤
        print("  步骤详情:")
        for step in info['steps']:
            print(f"    - {step['name']}: {step['description']}")
    else:
        print("[FAIL] 自定义工作流创建失败")
    
    return success

def example_cli_interface():
    """示例3：使用CLI接口"""
    print("\n" + "=" * 60)
    print("示例3：使用命令行界面")
    print("=" * 60)
    
    from cli_interface import ThesisCLI
    
    cli = ThesisCLI()
    print("[OK] CLI接口初始化成功")
    
    print("\n可以通过以下命令使用系统:")
    print("  python cli_interface.py workflow list")
    print("  python cli_interface.py workflow execute document_analysis --input 文档路径")
    print("  python cli_interface.py analyze 文档路径")
    print("  python cli_interface.py edit 文档路径")
    
    return True

def example_module_usage():
    """示例4：直接使用模块"""
    print("\n" + "=" * 60)
    print("示例4：直接使用独立模块")
    print("=" * 60)
    
    # 文档分析器
    from document_analyzer import analyze_document
    print("[OK] 导入文档分析器")
    
    # 格式检查器
    from format_checker import check_document_format
    print("[OK] 导入格式检查器")
    
    # 论文编辑器
    from thesis_editor import ThesisEditor
    print("[OK] 导入论文编辑器")
    
    # 工作流管理器
    from workflow_manager import WorkflowManager
    print("[OK] 导入工作流管理器")
    
    print("\n可以直接导入和使用这些模块:")
    print("  result = analyze_document('文档路径')")
    print("  format_result = check_document_format('文档路径', '配置路径')")
    print("  editor = ThesisEditor('文档路径')")
    print("  manager = WorkflowManager()")
    
    return True

def main():
    """主函数"""
    print("毕业论文工作流系统 - 使用示例")
    print("版本: 2.0.0")
    print("作者: 曾金昌")
    print()
    
    # 创建输出目录
    output_dir = Path("./example_output")
    output_dir.mkdir(exist_ok=True)
    
    try:
        # 运行示例
        example_document_analysis()
        example_custom_workflow()
        example_cli_interface()
        example_module_usage()
        
        print("\n" + "=" * 60)
        print("示例执行完成!")
        print("=" * 60)
        print("\n工作流系统已成功配置和测试。")
        print("主要功能:")
        print("  1. 文档分析工作流 - 自动分析文档结构和格式")
        print("  2. 文档编辑工作流 - 应用格式规范和编辑文档")
        print("  3. 批量处理工作流 - 批量处理多个文档")
        print("  4. 自定义工作流 - 创建自定义工作流程")
        print("  5. CLI界面 - 命令行操作")
        print("\n输出文件保存在: example_output/")
        
        return True
        
    except Exception as e:
        print(f"\n示例执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)