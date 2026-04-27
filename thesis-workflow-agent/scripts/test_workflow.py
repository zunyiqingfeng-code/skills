#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
工作流集成测试
==================
功能：测试工作流管理器与各模块的协同工作
测试项：
  1. 工作流管理器初始化
  2. 列出可用工作流
  3. 执行文档分析工作流（如果测试文档存在）
  4. 测试错误处理
"""

import os
import sys
import json
import datetime
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_workflow_manager():
    """测试工作流管理器"""
    print("=" * 60)
    print("工作流管理器集成测试")
    print("=" * 60)
    
    try:
        # 1. 测试工作流管理器初始化
        print("\n1. 初始化工作流管理器...")
        from workflow_manager import WorkflowManager
        manager = WorkflowManager()
        print("[OK] 工作流管理器初始化成功")
        
        # 2. 测试列出工作流
        print("\n2. 列出可用工作流...")
        workflows = manager.list_workflows()
        print(f"找到 {len(workflows)} 个工作流:")
        for wf in workflows:
            print(f"  - {wf['name']}: {wf['description']}")
        
        # 3. 获取工作流详情
        print("\n3. 获取工作流详情...")
        for wf_name in ["document_analysis", "document_editing", "batch_processing"]:
            info = manager.get_workflow_info(wf_name)
            if info:
                print(f"  - {wf_name}: {len(info['steps'])} 个步骤")
        
        # 4. 测试文档分析工作流（如果测试文档存在）
        print("\n4. 测试文档分析工作流...")
        test_doc = "C:\\Users\\曾金昌\\Desktop\\毕业论文_修改版.docx"
        
        if Path(test_doc).exists():
            print(f"测试文档存在: {Path(test_doc).name}")
            
            # 准备输入数据
            input_data = {
                "doc_path": test_doc,
                "config_path": "../config/formats/fujian_tech_college.json",
                "output_dir": "./test_output"
            }
            
            # 执行工作流
            print("执行文档分析工作流...")
            result = manager.execute("document_analysis", input_data)
            
            print(f"工作流执行结果:")
            print(f"  状态: {result.status.value}")
            print(f"  耗时: {result.duration:.2f}秒")
            print(f"  错误数: {len(result.errors)}")
            print(f"  警告数: {len(result.warnings)}")
            print(f"  输出文件: {len(result.output_files)}个")
            
            if result.errors:
                print(f"  错误详情:")
                for error in result.errors[:3]:  # 只显示前3个错误
                    print(f"    - {error}")
            
            # 生成报告
            report = manager.generate_report(result, "./test_output/workflow_report.txt")
            print(f"[OK] 测试报告已生成")
            
        else:
            print(f"测试文档不存在: {test_doc}")
            print("跳过实际工作流执行测试")
        
        # 5. 测试自定义工作流创建
        print("\n5. 测试自定义工作流创建...")
        custom_steps = [
            {
                "name": "test_step_1",
                "module": "document_analyzer",
                "method": "analyze_document",
                "parameters": {"doc_path": "${doc_path}"},
                "description": "测试步骤1"
            },
            {
                "name": "test_step_2", 
                "module": "format_checker",
                "method": "check_document_format",
                "parameters": {"doc_path": "${doc_path}"},
                "description": "测试步骤2"
            }
        ]
        
        success = manager.create_custom_workflow(
            name="test_workflow",
            steps=custom_steps,
            workflow_type="custom",
            description="测试自定义工作流"
        )
        
        if success:
            print("[OK] 自定义工作流创建成功")
            info = manager.get_workflow_info("test_workflow")
            print(f"  步骤数: {len(info['steps'])}")
        else:
            print("[FAIL] 自定义工作流创建失败")
        
        # 6. 测试错误处理
        print("\n6. 测试错误处理...")
        try:
            # 尝试执行不存在的工作流
            result = manager.execute("nonexistent_workflow", {})
            print("[FAIL] 应抛出异常但未抛出")
        except ValueError as e:
            print(f"[OK] 错误处理正常: {str(e)[:50]}...")
        
        print("\n" + "=" * 60)
        print("工作流管理器集成测试完成!")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_module_integration():
    """测试模块集成"""
    print("\n" + "=" * 60)
    print("模块集成测试")
    print("=" * 60)
    
    try:
        # 测试各个模块是否可以正常导入
        modules_to_test = [
            "word_connect",
            "format_manager", 
            "template_engine",
            "content_generator",
            "quality_checker",
            "thesis_writer",
            "document_analyzer",
            "thesis_editor",
            "format_checker",
            "batch_processor",
            "workflow_manager"
        ]
        
        print(f"测试 {len(modules_to_test)} 个模块导入...")
        
        for module_name in modules_to_test:
            try:
                __import__(module_name)
                print(f"  [OK] {module_name}")
            except ImportError as e:
                print(f"  [FAIL] {module_name}: {e}")
        
        print("\n[OK] 模块导入测试完成")
        
        # 测试关键类实例化
        print("\n测试关键类实例化...")
        
        test_classes = [
            ("document_analyzer", "DocumentAnalyzer"),
            ("format_checker", "DocumentFormatChecker"),
            ("quality_checker", "QualityChecker"),
            ("thesis_editor", "ThesisEditor"),
            ("batch_processor", "BatchProcessor"),
            ("workflow_manager", "WorkflowManager")
        ]
        
        for module_name, class_name in test_classes:
            try:
                module = __import__(module_name, fromlist=[class_name])
                cls = getattr(module, class_name)
                instance = cls()  # 尝试实例化
                print(f"  [OK] {class_name} 实例化成功")
            except Exception as e:
                print(f"  [FAIL] {class_name} 实例化失败: {e}")
        
        print("\n[OK] 类实例化测试完成")
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] 模块集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_cli_interface():
    """测试CLI接口"""
    print("\n" + "=" * 60)
    print("CLI接口测试")
    print("=" * 60)
    
    try:
        from cli_interface import ThesisCLI
        
        cli = ThesisCLI()
        print("[OK] CLI接口初始化成功")
        
        # 测试工作流列表命令
        print("\n测试工作流列表功能...")
        
        # 模拟args对象
        class MockArgs:
            def __init__(self):
                self.name = "list"
                self.input = None
                self.config = None
                self.output_dir = "./test_output"
                self.params = None
        
        try:
            cli.handle_workflow(MockArgs())
            print("[OK] 工作流列表命令处理成功")
        except Exception as e:
            print(f"[FAIL] 工作流列表命令失败: {e}")
        
        print("\n[OK] CLI接口测试完成")
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] CLI接口测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("毕业论文工作流系统集成测试")
    print("测试时间: " + datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print()
    
    # 创建测试输出目录
    test_output_dir = Path("./test_output")
    test_output_dir.mkdir(exist_ok=True)
    
    # 运行测试
    tests = [
        ("工作流管理器", test_workflow_manager),
        ("模块集成", test_module_integration),
        ("CLI接口", test_cli_interface)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"开始测试: {test_name}")
        print(f"{'='*60}")
        
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"测试异常: {e}")
            results.append((test_name, False))
    
    # 输出测试总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    total_tests = len(results)
    passed_tests = sum(1 for _, success in results if success)
    
    for test_name, success in results:
        status = "[OK] 通过" if success else "[FAIL] 失败"
        print(f"{status} {test_name}")
    
    print(f"\n总计: {passed_tests}/{total_tests} 个测试通过")
    
    if passed_tests == total_tests:
        print("\n[PASS] 所有测试通过!")
    else:
        print(f"\n[WARN]  {total_tests - passed_tests} 个测试失败")
    
    # 生成测试报告
    report_data = {
        "test_time": datetime.datetime.now().isoformat(),
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": total_tests - passed_tests,
        "results": [
            {
                "test_name": test_name,
                "passed": success
            }
            for test_name, success in results
        ]
    }
    
    report_path = test_output_dir / "integration_test_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n测试报告已保存: {report_path}")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    import datetime
    
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n测试发生异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)