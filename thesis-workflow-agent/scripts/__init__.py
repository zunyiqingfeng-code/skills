"""
论文工作流系统 - 基于Word COM接口的学术论文自动化工具包

主要模块:
- word_connect: Word COM接口连接
- format_manager: 格式规范管理
- template_engine: 模板解析引擎
- content_generator: 内容生成器
- quality_checker: 质量检查器
- thesis_writer: 论文生成器主类
- document_analyzer: 文档结构分析器
- thesis_editor: 论文编辑器
- format_checker: 格式检查器
- workflow_manager: 工作流管理器
- batch_processor: 批量处理器
- cli_interface: 命令行界面
"""

from .word_connect import WordConnect, WordConnection, cm_to_pt, pt_to_twips
from .format_manager import FormatManager
from .template_engine import TemplateEngine
from .content_generator import ContentGenerator, generate_thesis_framework
from .quality_checker import QualityChecker, create_quality_checker
from .thesis_writer import ThesisWriter, create_thesis_from_dict
from .document_analyzer import DocumentAnalyzer, analyze_document, generate_analysis_report
from .thesis_editor import ThesisEditor, open_thesis_editor, analyze_and_edit
from .format_checker import DocumentFormatChecker, BatchFormatChecker, check_document_format, check_documents_batch
from .workflow_manager import WorkflowManager, WorkflowExecutor, create_workflow_manager, execute_workflow_simple
from .batch_processor import BatchProcessor, process_documents_batch
from .cli_interface import ThesisCLI, main

__version__ = "2.0.0"
__author__ = "曾金昌"
__all__ = [
    "WordConnect",
    "WordConnection",
    "FormatManager",
    "TemplateEngine",
    "ContentGenerator",
    "QualityChecker",
    "ThesisWriter",
    "DocumentAnalyzer",
    "ThesisEditor",
    "DocumentFormatChecker",
    "BatchFormatChecker",
    "WorkflowManager",
    "WorkflowExecutor",
    "BatchProcessor",
    "ThesisCLI",
    "main",
    "generate_thesis_framework",
    "create_quality_checker",
    "create_thesis_from_dict",
    "analyze_document",
    "generate_analysis_report",
    "open_thesis_editor",
    "analyze_and_edit",
    "check_document_format",
    "check_documents_batch",
    "create_workflow_manager",
    "execute_workflow_simple",
    "process_documents_batch",
    "cm_to_pt",
    "pt_to_twips",
]