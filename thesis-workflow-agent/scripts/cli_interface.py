#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
命令行界面模块
=================
功能：论文工作流系统的命令行接口
特性：
  [PASS] 创建新论文
  [PASS] 应用格式规范
  [PASS] 检查论文质量
  [PASS] 生成内容建议
  [PASS] 批量处理功能
"""

import sys
import os
import argparse
import json
from pathlib import Path
from typing import Dict, List, Any

# 导入项目模块
try:
    # 作为包导入
    from .word_connect import WordConnect
    from .format_manager import FormatManager
    from .template_engine import TemplateEngine
    from .content_generator import ContentGenerator, generate_thesis_framework
    from .quality_checker import QualityChecker, create_quality_checker
    from .thesis_writer import ThesisWriter, create_thesis_from_dict
    from .workflow_manager import WorkflowManager, create_workflow_manager
except ImportError:
    # 如果从脚本目录直接运行
    try:
        from word_connect import WordConnect
        from format_manager import FormatManager
        from template_engine import TemplateEngine
        from content_generator import ContentGenerator, generate_thesis_framework
        from quality_checker import QualityChecker, create_quality_checker
        from thesis_writer import ThesisWriter, create_thesis_from_dict
        from workflow_manager import WorkflowManager, create_workflow_manager
    except ImportError:
        # 最后尝试添加路径
        import sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from word_connect import WordConnect
        from format_manager import FormatManager
        from template_engine import TemplateEngine
        from content_generator import ContentGenerator, generate_thesis_framework
        from quality_checker import QualityChecker, create_quality_checker
        from thesis_writer import ThesisWriter, create_thesis_from_dict
        from workflow_manager import WorkflowManager, create_workflow_manager

# ============================================================
# 命令行处理器
# ============================================================

class ThesisCLI:
    """论文工作流命令行界面"""
    
    def __init__(self):
        """初始化CLI"""
        self.config_dir = os.path.join(os.path.dirname(__file__), "..", "config")
        self.formats_dir = os.path.join(self.config_dir, "formats")
        self.templates_dir = os.path.join(self.config_dir, "templates")
        
        # 确保目录存在
        os.makedirs(self.formats_dir, exist_ok=True)
        os.makedirs(self.templates_dir, exist_ok=True)
        
    def handle_create(self, args):
        """
        处理创建新论文命令
        
        参数：
            args: argparse命名空间
        """
        print(f"创建新论文: {args.title}")
        print(f"作者: {args.author}")
        print(f"研究领域: {args.field}")
        
        try:
            # 生成论文框架
            generator = ContentGenerator(field=args.field)
            content = generator.generate_complete_thesis_content(
                title=args.title,
                author=args.author,
                school=args.school,
                major=args.major,
                advisor=args.advisor,
                year=args.year
            )
            
            # 保存内容到JSON文件
            output_json = args.output.replace('.docx', '.json') if args.output.endswith('.docx') else args.output + '.json'
            with open(output_json, 'w', encoding='utf-8') as f:
                json.dump(content, f, ensure_ascii=False, indent=2)
            
            print(f"[OK] 论文框架已保存到: {output_json}")
            
            # 如果指定了直接生成Word文档
            if args.generate_docx:
                print("正在生成Word文档...")
                result = create_thesis_from_dict(content, args.output)
                
                if result["success"]:
                    print(f"[OK] Word文档已生成: {result['path']}")
                else:
                    print(f"[FAIL] Word文档生成失败: {result.get('error', '未知错误')}")
            
            # 显示生成的内容摘要
            print(f"\n生成内容摘要:")
            print(f"  - 标题: {content['title']}")
            print(f"  - 作者: {content['author']}")
            print(f"  - 章节数: {len(content.get('chapters', []))}")
            print(f"  - 参考文献数: {len(content.get('references', []))}")
            print(f"  - 关键词: {', '.join(content.get('keywords_zh', []))}")
            
        except Exception as e:
            print(f"[FAIL] 创建失败: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_check(self, args):
        """
        处理检查论文质量命令
        
        参数：
            args: argparse命名空间
        """
        print(f"检查论文质量: {args.input}")
        
        try:
            # 加载论文内容
            if args.input.endswith('.json'):
                with open(args.input, 'r', encoding='utf-8') as f:
                    content = json.load(f)
            elif args.input.endswith('.docx'):
                # 从Word文档提取内容（简化版本）
                print("警告: Word文档内容提取功能待完善，目前仅支持JSON格式")
                return
            else:
                print("错误: 不支持的文件格式，请使用JSON格式")
                return
            
            # 创建质量检查器
            format_config = os.path.join(self.formats_dir, "fujian_tech_college.json")
            checker = create_quality_checker(format_config)
            
            # 检查内容完整性
            content_result = checker.check_content_completeness(content)
            
            # 生成格式检查的模拟数据（实际应用中应从Word文档读取）
            document_info = {
                "margins": {"top": 2.54, "bottom": 2.54, "left": 3.17, "right": 3.17},
                "fonts": [],
                "paragraph": {"line_spacing": 1.5, "indent": 2.0},
                "sections": [],
                "references": content.get("references", [])
            }
            
            format_result = checker.check_document_format(document_info)
            
            # 生成报告
            report = checker.generate_report(format_result, content_result)
            
            # 显示报告
            print(f"\n质量检查报告:")
            print(f"  - 总体状态: {'通过 [OK]' if report['overall_passed'] else '未通过 [FAIL]'}")
            print(f"  - 总错误数: {report['total_errors']}")
            print(f"  - 总警告数: {report['total_warnings']}")
            
            if content_result['content_errors']:
                print(f"\n内容错误:")
                for error in content_result['content_errors']:
                    print(f"  [FAIL] {error}")
            
            if content_result['content_warnings']:
                print(f"\n内容警告:")
                for warning in content_result['content_warnings']:
                    print(f"  [WARN] {warning}")
            
            if format_result['format_errors']:
                print(f"\n格式错误:")
                for error in format_result['format_errors']:
                    print(f"  [FAIL] {error}")
            
            print(f"\n改进建议:")
            for recommendation in report['recommendations']:
                print(f"  • {recommendation}")
            
            # 保存报告
            if args.report:
                report_file = args.report
                with open(report_file, 'w', encoding='utf-8') as f:
                    json.dump(report, f, ensure_ascii=False, indent=2)
                print(f"\n[OK] 检查报告已保存到: {report_file}")
            
        except Exception as e:
            print(f"[FAIL] 检查失败: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_format(self, args):
        """
        处理应用格式命令
        
        参数：
            args: argparse命名空间
        """
        print(f"应用格式规范到: {args.input}")
        
        try:
            # 连接Word
            word = WordConnect(visible=args.visible)
            doc = word.open_document(args.input)
            
            # 加载格式规范
            format_name = args.format or "fujian_tech_college"
            format_file = os.path.join(self.formats_dir, f"{format_name}.json")
            
            if not os.path.exists(format_file):
                print(f"错误: 格式规范文件不存在: {format_file}")
                print(f"可用的格式规范: {', '.join(os.listdir(self.formats_dir))}")
                return
            
            format_manager = FormatManager(format_file)
            
            # 应用格式
            print("正在应用格式规范...")
            format_manager.apply_to_document(doc)
            
            # 保存文档
            if args.output:
                output_path = args.output
            else:
                base, ext = os.path.splitext(args.input)
                output_path = f"{base}_格式化{ext}"
            
            doc.SaveAs(output_path)
            print(f"[OK] 格式已应用到: {output_path}")
            
            # 关闭文档
            word.close_document(doc)
            
        except Exception as e:
            print(f"[FAIL] 格式化失败: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_generate(self, args):
        """
        处理生成内容命令
        
        参数：
            args: argparse命名空间
        """
        print(f"生成论文内容: {args.topic}")
        
        try:
            # 创建内容生成器
            generator = ContentGenerator(field=args.field)
            
            if args.type == "abstract":
                # 生成摘要
                abstract = generator.generate_abstract(args.topic, language=args.language)
                print(f"\n{args.language.upper()}摘要:")
                print("-" * 60)
                print(abstract['content'])
                print("-" * 60)
                
                # 保存到文件
                if args.output:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        f.write(abstract['content'])
                    print(f"\n[OK] 摘要已保存到: {args.output}")
            
            elif args.type == "keywords":
                # 生成关键词
                keywords = generator.generate_keywords(args.topic, count=args.count)
                print(f"\n关键词建议:")
                print("-" * 60)
                for i, kw in enumerate(keywords, 1):
                    print(f"{i}. {kw}")
                print("-" * 60)
                
                # 保存到文件
                if args.output:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        f.write('\n'.join(keywords))
                    print(f"\n[OK] 关键词已保存到: {args.output}")
            
            elif args.type == "references":
                # 生成参考文献
                references = generator.generate_references(args.topic, count=args.count)
                print(f"\n参考文献建议:")
                print("-" * 60)
                for ref in references:
                    print(ref)
                print("-" * 60)
                
                # 保存到文件
                if args.output:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        f.write('\n'.join(references))
                    print(f"\n[OK] 参考文献已保存到: {args.output}")
            
            elif args.type == "framework":
                # 生成完整框架
                framework = generate_thesis_framework(
                    title=args.topic,
                    author=args.author or "作者姓名",
                    field=args.field
                )
                
                print(f"\n论文框架已生成:")
                print(f"- 标题: {framework['title']}")
                print(f"- 章节数: {len(framework.get('chapters', []))}")
                
                # 保存到文件
                if args.output:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        json.dump(framework, f, ensure_ascii=False, indent=2)
                    print(f"\n[OK] 论文框架已保存到: {args.output}")
            
        except Exception as e:
            print(f"[FAIL] 生成失败: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_list(self, args):
        """
        处理列出资源命令
        
        参数：
            args: argparse命名空间
        """
        if args.type == "formats":
            print("可用的格式规范:")
            print("-" * 60)
            for file in os.listdir(self.formats_dir):
                if file.endswith('.json'):
                    print(f"  • {file}")
        
        elif args.type == "templates":
            print("可用的模板:")
            print("-" * 60)
            for file in os.listdir(self.templates_dir):
                if file.endswith('.docx'):
                    print(f"  • {file}")
        
        elif args.type == "examples":
            examples_dir = os.path.join(os.path.dirname(__file__), "..", "examples")
            if os.path.exists(examples_dir):
                print("示例文件:")
                print("-" * 60)
                for file in os.listdir(examples_dir):
                    print(f"  • {file}")
            else:
                print("示例目录不存在")
        
        print("-" * 60)
    
    def handle_template(self, args):
        """
        处理模板操作命令
        
        参数：
            args: argparse命名空间
        """
        if args.action == "create":
            print(f"从模板创建新文档: {args.template} -> {args.output}")
            
            try:
                # 加载模板
                template_path = os.path.join(self.templates_dir, args.template)
                if not os.path.exists(template_path):
                    print(f"错误: 模板不存在: {template_path}")
                    return
                
                # 创建模板引擎
                engine = TemplateEngine(template_path)
                
                # 获取模板占位符
                placeholders = engine.get_placeholders()
                print(f"模板占位符: {', '.join(placeholders)}")
                
                # 如果提供了数据文件，加载数据
                data = {}
                if args.data:
                    with open(args.data, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                
                # 生成新文档
                result = engine.generate_document(data, args.output)
                
                if result["success"]:
                    print(f"[OK] 新文档已创建: {result['output_path']}")
                else:
                    print(f"[FAIL] 创建失败: {result.get('error', '未知错误')}")
                
            except Exception as e:
                print(f"[FAIL] 模板操作失败: {e}")
                import traceback
                traceback.print_exc()
        
        elif args.action == "analyze":
            print(f"分析模板: {args.template}")
            
            try:
                template_path = os.path.join(self.templates_dir, args.template)
                engine = TemplateEngine(template_path)
                
                structure = engine.get_structure()
                placeholders = engine.get_placeholders()
                
                print(f"模板结构:")
                print(json.dumps(structure, ensure_ascii=False, indent=2))
                print(f"\n占位符: {', '.join(placeholders)}")
                
            except Exception as e:
                print(f"[FAIL] 分析失败: {e}")
                import traceback
                traceback.print_exc()
    
    def handle_workflow(self, args):
        """
        处理工作流命令
        
        参数：
            args: argparse命名空间
        """
        print(f"执行工作流: {args.name}")
        
        try:
            # 创建工作流管理器
            manager = WorkflowManager()
            
            # 准备输入数据
            input_data = {}
            
            if args.input:
                input_data["doc_path"] = args.input
            
            if args.config:
                input_data["config_path"] = args.config
            
            if args.output_dir:
                input_data["output_dir"] = args.output_dir
            
            # 解析额外参数
            extra_params = {}
            if args.params:
                try:
                    extra_params = json.loads(args.params)
                    input_data.update(extra_params)
                except json.JSONDecodeError as e:
                    print(f"警告: 参数解析失败: {e}")
            
            # 列出可用工作流
            if args.name == "list":
                workflows = manager.list_workflows()
                print(f"可用工作流 ({len(workflows)}个):")
                for wf in workflows:
                    print(f"  - {wf['name']}: {wf['description']}")
                    print(f"    类型: {wf['type']}, 步骤数: {wf['step_count']}")
                return
            
            # 执行工作流
            print(f"输入数据: {input_data}")
            print("开始执行工作流...")
            
            result = manager.execute(args.name, input_data)
            
            # 生成报告
            report = manager.generate_report(result)
            
            print(f"\n工作流执行完成:")
            print(f"  状态: {'成功' if result.status.value == 'completed' else '失败'}")
            print(f"  耗时: {result.duration:.2f}秒")
            print(f"  错误数: {len(result.errors)}")
            print(f"  警告数: {len(result.warnings)}")
            print(f"  输出文件: {len(result.output_files)}个")
            
            if result.output_files:
                print(f"  输出目录: {os.path.dirname(result.output_files[0])}")
            
            # 保存报告
            report_path = os.path.join(args.output_dir, f"workflow_report_{result.workflow_id}.txt")
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report)
            
            print(f"[OK] 详细报告已保存: {report_path}")
            
        except Exception as e:
            print(f"[FAIL] 工作流执行失败: {e}")
            import traceback
            traceback.print_exc()

# ============================================================
# 主函数
# ============================================================

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="论文工作流系统 - 自动化论文生成与格式管理",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s create -t "我的论文标题" -a "张三" --generate-docx
  %(prog)s check -i paper.json -r report.json
  %(prog)s format -i input.docx -o output.docx
  %(prog)s generate --type abstract --topic "深度学习研究"
  %(prog)s list --type formats
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="命令")
    
    # 创建新论文命令
    create_parser = subparsers.add_parser("create", help="创建新论文")
    create_parser.add_argument("-t", "--title", required=True, help="论文标题")
    create_parser.add_argument("-a", "--author", required=True, help="作者姓名")
    create_parser.add_argument("-f", "--field", default="计算机", help="研究领域")
    create_parser.add_argument("-s", "--school", default="某某大学", help="学校名称")
    create_parser.add_argument("-m", "--major", help="专业名称")
    create_parser.add_argument("-d", "--advisor", default="指导教师", help="指导教师")
    create_parser.add_argument("-y", "--year", default="2026", help="年份")
    create_parser.add_argument("-o", "--output", default="我的论文.docx", help="输出文件路径")
    create_parser.add_argument("--generate-docx", action="store_true", help="直接生成Word文档")
    
    # 检查论文质量命令
    check_parser = subparsers.add_parser("check", help="检查论文质量")
    check_parser.add_argument("-i", "--input", required=True, help="输入文件（JSON或DOCX）")
    check_parser.add_argument("-r", "--report", help="检查报告输出路径")
    
    # 应用格式命令
    format_parser = subparsers.add_parser("format", help="应用格式规范")
    format_parser.add_argument("-i", "--input", required=True, help="输入Word文档")
    format_parser.add_argument("-o", "--output", help="输出Word文档")
    format_parser.add_argument("-f", "--format", help="格式规范名称")
    format_parser.add_argument("--visible", action="store_true", help="显示Word窗口")
    
    # 生成内容命令
    generate_parser = subparsers.add_parser("generate", help="生成论文内容")
    generate_parser.add_argument("--type", required=True, 
                                choices=["abstract", "keywords", "references", "framework"],
                                help="内容类型")
    generate_parser.add_argument("--topic", required=True, help="研究主题")
    generate_parser.add_argument("-f", "--field", default="计算机", help="研究领域")
    generate_parser.add_argument("-l", "--language", default="zh", choices=["zh", "en"], help="语言")
    generate_parser.add_argument("-c", "--count", type=int, default=5, help="数量")
    generate_parser.add_argument("-a", "--author", help="作者姓名（仅用于framework类型）")
    generate_parser.add_argument("-o", "--output", help="输出文件路径")
    
    # 列出资源命令
    list_parser = subparsers.add_parser("list", help="列出可用资源")
    list_parser.add_argument("--type", required=True, 
                            choices=["formats", "templates", "examples"],
                            help="资源类型")
    
    # 模板操作命令
    template_parser = subparsers.add_parser("template", help="模板操作")
    template_parser.add_argument("--action", required=True, 
                                choices=["create", "analyze"],
                                help="操作类型")
    template_parser.add_argument("--template", required=True, help="模板文件名")
    template_parser.add_argument("-o", "--output", help="输出文件路径")
    template_parser.add_argument("-d", "--data", help="数据文件路径（JSON格式）")
    
    # 工作流命令
    workflow_parser = subparsers.add_parser("workflow", help="执行工作流")
    workflow_parser.add_argument("--name", required=True, help="工作流名称")
    workflow_parser.add_argument("--input", help="输入文件路径")
    workflow_parser.add_argument("--config", help="配置文件路径")
    workflow_parser.add_argument("--output-dir", default="./workflow_output", help="输出目录")
    workflow_parser.add_argument("--params", help="额外参数（JSON格式）")
    
    # 解析参数
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 创建CLI处理器
    cli = ThesisCLI()
    
    # 执行命令
    if args.command == "create":
        cli.handle_create(args)
    elif args.command == "check":
        cli.handle_check(args)
    elif args.command == "format":
        cli.handle_format(args)
    elif args.command == "generate":
        cli.handle_generate(args)
    elif args.command == "list":
        cli.handle_list(args)
    elif args.command == "template":
        cli.handle_template(args)
    elif args.command == "workflow":
        cli.handle_workflow(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()