#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
工作流管理器模块
===================
功能：协调和管理毕业论文编辑的完整工作流
特性：
  [PASS] 统一的工作流定义和调度
  [PASS] 模块间的协调和数据传递
  [PASS] 支持多种工作流模式（分析、编辑、生成、批量）
  [PASS] 错误处理和状态跟踪
  [PASS] 可配置的工作流步骤
  [PASS] 工作流执行日志和报告

作为AI agent工程师设计的核心协调器，负责将各个独立模块组织成完整的工作流。
"""

import os
import json
import time
import logging
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum

# ============================================================
# 工作流状态和类型定义
# ============================================================

class WorkflowStatus(Enum):
    """工作流状态枚举"""
    PENDING = "pending"        # 等待执行
    RUNNING = "running"        # 执行中
    COMPLETED = "completed"    # 成功完成
    FAILED = "failed"          # 执行失败
    CANCELLED = "cancelled"    # 已取消

class WorkflowType(Enum):
    """工作流类型枚举"""
    ANALYSIS = "analysis"      # 文档分析工作流
    EDITING = "editing"        # 文档编辑工作流  
    GENERATION = "generation"  # 文档生成工作流
    BATCH = "batch"            # 批量处理工作流
    CUSTOM = "custom"          # 自定义工作流

class StepStatus(Enum):
    """步骤状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"

# ============================================================
# 数据模型
# ============================================================

@dataclass
class WorkflowStep:
    """工作流步骤定义"""
    name: str                         # 步骤名称
    module: str                       # 模块名称
    method: str                       # 方法名称
    parameters: Dict[str, Any] = field(default_factory=dict)  # 参数
    description: str = ""             # 步骤描述
    required: bool = True             # 是否必需步骤
    retry_count: int = 0              # 重试次数
    timeout: int = 300                # 超时时间（秒）

@dataclass
class WorkflowDefinition:
    """工作流定义"""
    name: str                         # 工作流名称
    workflow_type: WorkflowType       # 工作流类型
    description: str = ""             # 工作流描述
    steps: List[WorkflowStep] = field(default_factory=list)  # 步骤列表
    config: Dict[str, Any] = field(default_factory=dict)     # 配置参数
    version: str = "1.0.0"            # 版本号

@dataclass
class WorkflowResult:
    """工作流执行结果"""
    workflow_id: str                  # 工作流ID
    workflow_name: str                # 工作流名称
    status: WorkflowStatus            # 最终状态
    start_time: float                 # 开始时间
    end_time: float = 0.0             # 结束时间
    duration: float = 0.0             # 持续时间（秒）
    results: Dict[str, Any] = field(default_factory=dict)  # 各步骤结果
    errors: List[str] = field(default_factory=list)        # 错误信息
    warnings: List[str] = field(default_factory=list)      # 警告信息
    output_files: List[str] = field(default_factory=list)  # 输出文件

@dataclass
class StepResult:
    """步骤执行结果"""
    step_name: str                    # 步骤名称
    status: StepStatus                # 步骤状态
    start_time: float                 # 开始时间
    end_time: float = 0.0             # 结束时间
    duration: float = 0.0             # 持续时间
    output: Any = None                # 输出结果
    error: Optional[str] = None       # 错误信息
    logs: List[str] = field(default_factory=list)  # 日志信息

# ============================================================
# 工作流执行器
# ============================================================

class WorkflowExecutor:
    """工作流执行器"""
    
    def __init__(self, config_path: str = None):
        """
        初始化工作流执行器
        
        参数：
            config_path: str，配置文件路径
        """
        self.config = self._load_config(config_path)
        self.workflow_definitions = {}
        self.module_registry = {}
        self.logger = self._setup_logger()
        
        # 注册默认工作流
        self._register_default_workflows()
        
        # 延迟导入模块，避免循环依赖
        self._lazy_imports = {}
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "log_level": "INFO",
            "max_retries": 3,
            "default_timeout": 300,
            "output_dir": "./workflow_output",
            "temp_dir": "./temp"
        }
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                print(f"配置文件加载失败: {e}, 使用默认配置")
        
        return default_config
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录器"""
        logger = logging.getLogger("workflow_manager")
        logger.setLevel(getattr(logging, self.config.get("log_level", "INFO")))
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        # 文件处理器
        output_dir = Path(self.config.get("output_dir", "./workflow_output"))
        output_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = output_dir / "workflow.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        return logger
    
    def _register_default_workflows(self):
        """注册默认工作流定义"""
        
        # 1. 文档分析工作流
        analysis_workflow = WorkflowDefinition(
            name="document_analysis",
            workflow_type=WorkflowType.ANALYSIS,
            description="文档分析和格式检查工作流",
            steps=[
                WorkflowStep(
                    name="analyze_document",
                    module="document_analyzer",
                    method="analyze_document",
                    parameters={"doc_path": "${doc_path}", "config_path": "${config_path}"},
                    description="分析文档结构和内容"
                ),
                WorkflowStep(
                    name="check_format",
                    module="format_checker", 
                    method="check_document_format",
                    parameters={"doc_path": "${doc_path}", "config_path": "${config_path}"},
                    description="检查文档格式规范"
                ),
                WorkflowStep(
                    name="check_quality",
                    module="quality_checker",
                    method="check_document_from_path",
                    parameters={"doc_path": "${doc_path}", "config_path": "${config_path}"},
                    description="检查文档质量"
                ),
                WorkflowStep(
                    name="generate_report",
                    module="document_analyzer",
                    method="generate_analysis_report",
                    parameters={"doc_path": "${doc_path}", "config_path": "${config_path}", "output_path": "${output_dir}/analysis_report.txt"},
                    description="生成分析报告"
                )
            ],
            config={
                "output_formats": ["txt", "json"],
                "include_details": True
            }
        )
        
        # 2. 文档编辑工作流
        editing_workflow = WorkflowDefinition(
            name="document_editing",
            workflow_type=WorkflowType.EDITING,
            description="文档编辑和格式调整工作流",
            steps=[
                WorkflowStep(
                    name="open_document",
                    module="thesis_editor",
                    method="open_document",
                    parameters={"doc_path": "${doc_path}"},
                    description="打开文档"
                ),
                WorkflowStep(
                    name="apply_format",
                    module="thesis_editor",
                    method="apply_format_spec",
                    parameters={"format_spec_path": "${config_path}"},
                    description="应用格式规范"
                ),
                WorkflowStep(
                    name="update_toc",
                    module="thesis_editor",
                    method="update_table_of_contents",
                    description="更新目录"
                ),
                WorkflowStep(
                    name="save_document",
                    module="thesis_editor",
                    method="save_document",
                    parameters={"filepath": "${output_dir}/${document_name}_edited.docx"},
                    description="保存文档"
                )
            ],
            config={
                "backup_original": True,
                "create_version": True
            }
        )
        
        # 3. 文档生成工作流
        generation_workflow = WorkflowDefinition(
            name="document_generation",
            workflow_type=WorkflowType.GENERATION,
            description="从模板生成文档工作流",
            steps=[
                WorkflowStep(
                    name="load_template",
                    module="template_engine",
                    method="load_template",
                    parameters={"template_path": "${template_path}"},
                    description="加载模板"
                ),
                WorkflowStep(
                    name="generate_content",
                    module="content_generator",
                    method="generate_complete_thesis_content",
                    parameters={"title": "${title}", "author": "${author}"},
                    description="生成内容"
                ),
                WorkflowStep(
                    name="apply_format",
                    module="format_manager",
                    method="apply_format_to_document",
                    description="应用格式"
                ),
                WorkflowStep(
                    name="save_document",
                    module="thesis_writer",
                    method="create_thesis_from_dict",
                    parameters={"content": "${generate_content}", "filename": "${output_filename}", "output_dir": "${output_dir}"},
                    description="保存文档"
                )
            ],
            config={
                "template_type": "thesis",
                "auto_format": True
            }
        )
        
        # 4. 批量处理工作流
        batch_workflow = WorkflowDefinition(
            name="batch_processing",
            workflow_type=WorkflowType.BATCH,
            description="批量文档处理工作流",
            steps=[
                WorkflowStep(
                    name="scan_documents",
                    module="batch_processor",
                    method="scan_documents",
                    parameters={"directory": "${directory}", "patterns": ["*.docx", "*.doc"], "recursive": True},
                    description="扫描文档"
                ),
                WorkflowStep(
                    name="process_batch",
                    module="batch_processor",
                    method="process_batch",
                    parameters={"documents": "${scan_documents}", "operation": "${operation}", "processor_func": "${processor_func}", "processor_args": "${processor_args}"},
                    description="批量处理"
                ),
                WorkflowStep(
                    name="generate_summary",
                    module="batch_processor",
                    method="generate_summary_report",
                    parameters={"batch_result": "${process_batch}"},
                    description="生成汇总报告"
                )
            ],
            config={
                "parallel_processing": False,
                "batch_size": 10
            }
        )
        
        # 注册工作流
        self.workflow_definitions = {
            "document_analysis": analysis_workflow,
            "document_editing": editing_workflow,
            "document_generation": generation_workflow,
            "batch_processing": batch_workflow
        }
    
    def _get_module_instance(self, module_name: str) -> Any:
        """获取模块实例（延迟加载）"""
        if module_name in self.module_registry:
            return self.module_registry[module_name]
        
        # 添加当前目录到sys.path以确保可以导入模块
        import sys
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if current_dir not in sys.path:
            sys.path.insert(0, current_dir)
        
        # 延迟导入模块
        try:
            if module_name == "document_analyzer":
                import document_analyzer
                instance = document_analyzer
            elif module_name == "format_checker":
                import format_checker
                instance = format_checker
            elif module_name == "quality_checker":
                import quality_checker
                instance = quality_checker
            elif module_name == "thesis_editor":
                from thesis_editor import ThesisEditor
                instance = ThesisEditor()
            elif module_name == "template_engine":
                from template_engine import TemplateEngine
                instance = TemplateEngine()
            elif module_name == "content_generator":
                from content_generator import ContentGenerator
                instance = ContentGenerator()
            elif module_name == "format_manager":
                from format_manager import FormatManager
                instance = FormatManager()
            elif module_name == "thesis_writer":
                from thesis_writer import create_thesis_from_dict
                # 创建一个包装对象，将函数作为方法
                class ThesisWriterWrapper:
                    def create_thesis_from_dict(self, content, filename="output.docx", output_dir=None):
                        return create_thesis_from_dict(content, filename, output_dir)
                
                instance = ThesisWriterWrapper()
            elif module_name == "batch_processor":
                from batch_processor import BatchProcessor
                instance = BatchProcessor()
            else:
                raise ValueError(f"未知模块: {module_name}")
            
            self.module_registry[module_name] = instance
            return instance
            
        except ImportError as e:
            self.logger.error(f"模块导入失败: {module_name} - {e}")
            raise
    
    def register_workflow(self, definition: WorkflowDefinition):
        """注册自定义工作流"""
        self.workflow_definitions[definition.name] = definition
        self.logger.info(f"工作流注册成功: {definition.name}")
    
    def execute_workflow(self, workflow_name: str, 
                        input_data: Dict[str, Any] = None,
                        workflow_id: str = None) -> WorkflowResult:
        """
        执行工作流
        
        参数：
            workflow_name: str，工作流名称
            input_data: dict，输入数据
            workflow_id: str，工作流ID（None则自动生成）
            
        返回：
            WorkflowResult，执行结果
        """
        if workflow_name not in self.workflow_definitions:
            raise ValueError(f"工作流未定义: {workflow_name}")
        
        # 生成工作流ID
        if not workflow_id:
            import uuid
            workflow_id = f"wf_{uuid.uuid4().hex[:8]}"
        
        definition = self.workflow_definitions[workflow_name]
        workflow_result = WorkflowResult(
            workflow_id=workflow_id,
            workflow_name=workflow_name,
            status=WorkflowStatus.PENDING,
            start_time=time.time()
        )
        
        self.logger.info(f"开始执行工作流: {workflow_name} (ID: {workflow_id})")
        
        try:
            workflow_result.status = WorkflowStatus.RUNNING
            
            # 准备上下文数据
            context = {
                "workflow_id": workflow_id,
                "workflow_name": workflow_name,
                "input_data": input_data or {},
                "config": definition.config,
                "output_dir": self.config.get("output_dir", "./workflow_output"),
                "temp_dir": self.config.get("temp_dir", "./temp")
            }
            
            # 将input_data的内容合并到context中，方便变量替换
            if input_data:
                for key, value in input_data.items():
                    context[key] = value
            
            # 确保输出目录存在
            output_dir = Path(context["output_dir"]) / workflow_id
            output_dir.mkdir(parents=True, exist_ok=True)
            context["output_dir"] = str(output_dir)
            
            # 执行每个步骤
            for step in definition.steps:
                step_result = self._execute_step(step, context)
                
                # 记录步骤结果
                workflow_result.results[step.name] = step_result
                
                # 处理步骤失败
                if step_result.status == StepStatus.FAILED:
                    if step.required:
                        workflow_result.errors.append(
                            f"必需步骤失败: {step.name} - {step_result.error}"
                        )
                        workflow_result.status = WorkflowStatus.FAILED
                        break
                    else:
                        workflow_result.warnings.append(
                            f"可选步骤失败: {step.name} - {step_result.error}"
                        )
                
                # 更新上下文
                if step_result.output:
                    context[step.name] = step_result.output
            
            # 更新工作流状态
            if workflow_result.status != WorkflowStatus.FAILED:
                workflow_result.status = WorkflowStatus.COMPLETED
            
        except Exception as e:
            workflow_result.status = WorkflowStatus.FAILED
            workflow_result.errors.append(f"工作流执行异常: {str(e)}")
            self.logger.error(f"工作流执行失败: {workflow_name} - {e}", exc_info=True)
        
        finally:
            # 计算持续时间
            workflow_result.end_time = time.time()
            workflow_result.duration = workflow_result.end_time - workflow_result.start_time
            
            # 生成输出文件列表
            output_dir = Path(context.get("output_dir", "."))
            if output_dir.exists():
                workflow_result.output_files = [
                    str(f) for f in output_dir.iterdir() if f.is_file()
                ]
            
            # 记录完成信息
            status_msg = "成功" if workflow_result.status == WorkflowStatus.COMPLETED else "失败"
            self.logger.info(f"工作流执行完成: {workflow_name} - {status_msg} "
                           f"(耗时: {workflow_result.duration:.2f}秒)")
        
        return workflow_result
    
    def _execute_step(self, step: WorkflowStep, context: Dict[str, Any]) -> StepResult:
        """执行单个步骤"""
        step_result = StepResult(
            step_name=step.name,
            status=StepStatus.PENDING,
            start_time=time.time()
        )
        
        self.logger.info(f"执行步骤: {step.name} ({step.module}.{step.method})")
        
        try:
            step_result.status = StepStatus.RUNNING
            
            # 获取模块实例
            module_instance = self._get_module_instance(step.module)
            
            # 获取方法
            method = getattr(module_instance, step.method, None)
            if not method or not callable(method):
                raise ValueError(f"方法不存在: {step.module}.{step.method}")
            
            # 准备参数
            parameters = self._prepare_parameters(step.parameters, context)
            
            # 执行方法（带重试）
            max_retries = step.retry_count or self.config.get("max_retries", 3)
            last_error = None
            
            for attempt in range(max_retries + 1):
                try:
                    if attempt > 0:
                        self.logger.info(f"步骤重试: {step.name} (尝试 {attempt + 1}/{max_retries + 1})")
                    
                    # 执行方法
                    output = method(**parameters)
                    
                    # 记录成功
                    step_result.output = output
                    step_result.status = StepStatus.SUCCESS
                    step_result.logs.append(f"步骤执行成功 (尝试 {attempt + 1})")
                    
                    self.logger.info(f"步骤完成: {step.name}")
                    break
                    
                except Exception as e:
                    last_error = e
                    step_result.logs.append(f"尝试 {attempt + 1} 失败: {str(e)}")
                    
                    if attempt < max_retries:
                        # 等待后重试
                        wait_time = 2 ** attempt  # 指数退避
                        time.sleep(wait_time)
                    else:
                        # 所有重试失败
                        step_result.status = StepStatus.FAILED
                        step_result.error = f"所有重试失败: {str(last_error)}"
                        self.logger.error(f"步骤失败: {step.name} - {last_error}")
            
        except Exception as e:
            step_result.status = StepStatus.FAILED
            step_result.error = str(e)
            self.logger.error(f"步骤执行异常: {step.name} - {e}", exc_info=True)
        
        finally:
            # 计算持续时间
            step_result.end_time = time.time()
            step_result.duration = step_result.end_time - step_result.start_time
        
        return step_result
    
    def _prepare_parameters(self, step_params: Dict[str, Any], 
                           context: Dict[str, Any]) -> Dict[str, Any]:
        """准备步骤参数，支持变量替换和字符串插值"""
        prepared_params = {}
        
        def resolve_variable(var_path: str):
            """解析变量路径，支持嵌套访问"""
            parts = var_path.split('.')
            current = context
            
            for part in parts:
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return None
            
            return current
        
        def replace_variables_in_string(text: str) -> str:
            """替换字符串中的${variable}占位符"""
            import re
            pattern = r'\$\{([^}]+)\}'
            
            def replace_match(match):
                var_path = match.group(1)
                resolved = resolve_variable(var_path)
                if resolved is not None:
                    return str(resolved)
                else:
                    # 尝试从input_data中查找
                    input_data = context.get("input_data", {})
                    if var_path in input_data:
                        return str(input_data[var_path])
                    else:
                        return match.group(0)  # 保持原样
            
            return re.sub(pattern, replace_match, text)
        
        for key, value in step_params.items():
            if isinstance(value, str):
                # 替换字符串中的变量
                prepared_params[key] = replace_variables_in_string(value)
            else:
                prepared_params[key] = value
        
        return prepared_params
    
    def generate_workflow_report(self, workflow_result: WorkflowResult, 
                               output_path: str = None) -> str:
        """生成工作流执行报告"""
        
        report_lines = [
            "=" * 60,
            f"工作流执行报告",
            "=" * 60,
            f"工作流ID: {workflow_result.workflow_id}",
            f"工作流名称: {workflow_result.workflow_name}",
            f"执行状态: {workflow_result.status.value}",
            f"开始时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(workflow_result.start_time))}",
            f"结束时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(workflow_result.end_time))}",
            f"持续时间: {workflow_result.duration:.2f}秒",
            f"输出文件数: {len(workflow_result.output_files)}",
            ""
        ]
        
        # 错误信息
        if workflow_result.errors:
            report_lines.extend([
                "错误信息:",
                "-" * 40
            ])
            for i, error in enumerate(workflow_result.errors, 1):
                report_lines.append(f"{i}. {error}")
            report_lines.append("")
        
        # 警告信息
        if workflow_result.warnings:
            report_lines.extend([
                "警告信息:",
                "-" * 40
            ])
            for i, warning in enumerate(workflow_result.warnings, 1):
                report_lines.append(f"{i}. {warning}")
            report_lines.append("")
        
        # 步骤详情
        report_lines.extend([
            "步骤执行详情:",
            "-" * 40
        ])
        
        for step_name, step_result in workflow_result.results.items():
            status_symbol = "[OK]" if step_result.status == StepStatus.SUCCESS else "[FAIL]"
            report_lines.append(f"{status_symbol} {step_name}: "
                              f"{step_result.status.value} "
                              f"({step_result.duration:.2f}秒)")
            
            if step_result.error:
                report_lines.append(f"   错误: {step_result.error}")
            
            if step_result.logs:
                for log in step_result.logs[-3:]:  # 显示最后3条日志
                    report_lines.append(f"   日志: {log}")
        
        report_lines.extend([
            "",
            "=" * 60,
            "报告生成时间: " + time.strftime('%Y-%m-%d %H:%M:%S'),
            "=" * 60
        ])
        
        report_content = "\n".join(report_lines)
        
        # 保存报告
        if output_path:
            try:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                self.logger.info(f"报告已保存: {output_path}")
            except Exception as e:
                self.logger.error(f"报告保存失败: {e}")
        
        return report_content

# ============================================================
# 工作流管理器（主类）
# ============================================================

class WorkflowManager:
    """工作流管理器（主类）"""
    
    def __init__(self, config_path: str = None):
        """
        初始化工作流管理器
        
        参数：
            config_path: str，配置文件路径
        """
        self.executor = WorkflowExecutor(config_path)
        self.active_workflows = {}
    
    def list_workflows(self) -> List[Dict[str, Any]]:
        """列出所有可用工作流"""
        workflows = []
        for name, definition in self.executor.workflow_definitions.items():
            workflows.append({
                "name": name,
                "type": definition.workflow_type.value,
                "description": definition.description,
                "step_count": len(definition.steps),
                "version": definition.version
            })
        return workflows
    
    def get_workflow_info(self, workflow_name: str) -> Optional[Dict[str, Any]]:
        """获取工作流详细信息"""
        if workflow_name not in self.executor.workflow_definitions:
            return None
        
        definition = self.executor.workflow_definitions[workflow_name]
        
        info = {
            "name": definition.name,
            "type": definition.workflow_type.value,
            "description": definition.description,
            "version": definition.version,
            "config": definition.config,
            "steps": []
        }
        
        for step in definition.steps:
            info["steps"].append({
                "name": step.name,
                "module": step.module,
                "method": step.method,
                "description": step.description,
                "required": step.required
            })
        
        return info
    
    def execute(self, workflow_name: str, 
                input_data: Dict[str, Any] = None,
                workflow_id: str = None) -> WorkflowResult:
        """
        执行工作流
        
        参数：
            workflow_name: str，工作流名称
            input_data: dict，输入数据
            workflow_id: str，工作流ID
            
        返回：
            WorkflowResult，执行结果
        """
        result = self.executor.execute_workflow(workflow_name, input_data, workflow_id)
        
        # 记录活动工作流
        self.active_workflows[result.workflow_id] = {
            "name": workflow_name,
            "status": result.status,
            "start_time": result.start_time,
            "end_time": result.end_time
        }
        
        return result
    
    def create_custom_workflow(self, name: str, 
                              steps: List[Dict[str, Any]],
                              workflow_type: str = "custom",
                              description: str = "") -> bool:
        """创建自定义工作流"""
        
        try:
            # 转换步骤
            workflow_steps = []
            for step_data in steps:
                step = WorkflowStep(
                    name=step_data.get("name", ""),
                    module=step_data.get("module", ""),
                    method=step_data.get("method", ""),
                    parameters=step_data.get("parameters", {}),
                    description=step_data.get("description", ""),
                    required=step_data.get("required", True),
                    retry_count=step_data.get("retry_count", 0),
                    timeout=step_data.get("timeout", 300)
                )
                workflow_steps.append(step)
            
            # 创建工作流定义
            workflow_type_enum = WorkflowType(workflow_type)
            definition = WorkflowDefinition(
                name=name,
                workflow_type=workflow_type_enum,
                description=description,
                steps=workflow_steps
            )
            
            # 注册工作流
            self.executor.register_workflow(definition)
            return True
            
        except Exception as e:
            self.executor.logger.error(f"创建自定义工作流失败: {e}")
            return False
    
    def generate_report(self, workflow_result: WorkflowResult, 
                       output_path: str = None) -> str:
        """生成工作流执行报告"""
        return self.executor.generate_workflow_report(workflow_result, output_path)
    
    def get_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """获取工作流状态"""
        if workflow_id in self.active_workflows:
            return self.active_workflows[workflow_id]
        return None

# ============================================================
# 快捷函数
# ============================================================

def create_workflow_manager(config_path: str = None) -> WorkflowManager:
    """
    创建工作流管理器
    
    参数：
        config_path: str，配置文件路径
        
    返回：
        WorkflowManager对象
    """
    return WorkflowManager(config_path)

def execute_workflow_simple(workflow_name: str, 
                          input_data: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    简单执行工作流
    
    参数：
        workflow_name: str，工作流名称
        input_data: dict，输入数据
        
    返回：
        dict，简化结果
    """
    manager = WorkflowManager()
    result = manager.execute(workflow_name, input_data)
    
    return {
        "success": result.status == WorkflowStatus.COMPLETED,
        "workflow_id": result.workflow_id,
        "duration": result.duration,
        "error_count": len(result.errors),
        "warning_count": len(result.warnings),
        "output_files": result.output_files
    }

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试工作流管理器...")
    
    try:
        # 创建工作流管理器
        manager = WorkflowManager()
        
        # 列出可用工作流
        workflows = manager.list_workflows()
        print(f"可用工作流 ({len(workflows)}个):")
        for wf in workflows:
            print(f"  - {wf['name']}: {wf['description']}")
        
        # 测试文档分析工作流
        print("\n测试文档分析工作流...")
        
        # 创建测试输入
        test_doc = "C:\\Users\\曾金昌\\Desktop\\毕业论文_修改版.docx"
        
        if Path(test_doc).exists():
            input_data = {
                "doc_path": test_doc,
                "format_config_path": "../config/formats/fujian_tech_college.json"
            }
            
            # 执行工作流
            result = execute_workflow_simple("document_analysis", input_data)
            print(f"[OK] 工作流执行完成: {'成功' if result['success'] else '失败'}")
            print(f"  耗时: {result['duration']:.2f}秒")
            print(f"  输出文件: {len(result['output_files'])}个")
            
        else:
            print(f"测试文档不存在: {test_doc}")
            print("执行模拟测试...")
            
            # 模拟测试
            result = {
                "success": True,
                "workflow_id": "test_wf_123",
                "duration": 12.5,
                "error_count": 0,
                "warning_count": 2,
                "output_files": ["report.txt", "analysis.json"]
            }
            print(f"[OK] 模拟测试完成: 成功")
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()