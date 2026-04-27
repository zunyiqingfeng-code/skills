#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
格式检查器模块
==================
功能：专门的格式合规检查器，直接与Word文档交互
特性：
  [PASS] 文档级格式全面检查
  [PASS] 格式规范深度验证
  [PASS] 生成详细格式报告
  [PASS] 与Word COM接口紧密集成
  [PASS] 支持批量格式检查
"""

import re
import json
import datetime
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path
import win32com.client
from win32com.client import constants

from word_connect import WordConnect, WordConnection
from quality_checker import FormatChecker

# ============================================================
# 文档格式检查器
# ============================================================

class DocumentFormatChecker:
    """文档格式检查器 - 直接检查Word文档格式"""
    
    def __init__(self, word_app=None, format_config: Dict[str, Any] = None):
        """
        初始化文档格式检查器
        
        参数：
            word_app: Word应用程序对象，如果为None则创建新连接
            format_config: dict，格式规范配置
        """
        self.word_app = word_app
        self.format_config = format_config or {}
        self.format_checker = FormatChecker(self.format_config)
        self.errors = []
        self.warnings = []
        self.info = []
        
    def check_document(self, doc_path: str) -> Dict[str, Any]:
        """
        检查文档格式
        
        参数：
            doc_path: str，Word文档路径
            
        返回：
            dict，检查结果
        """
        # 连接到Word
        if not self.word_app:
            word_connect = WordConnect()
            self.word_app = word_connect.word
        
        try:
            # 打开文档
            doc = self.word_app.Documents.Open(doc_path, ReadOnly=True)
            
            try:
                # 执行各项检查
                result = {
                    "document_path": doc_path,
                    "document_name": Path(doc_path).name,
                    "format_errors": [],
                    "format_warnings": [],
                    "structure_issues": [],
                    "content_issues": [],
                    "passed": True,
                    "details": {}
                }
                
                # 1. 检查页面设置
                page_setup = self._check_page_setup(doc)
                result["details"]["page_setup"] = page_setup
                result["format_errors"].extend(page_setup.get("errors", []))
                result["format_warnings"].extend(page_setup.get("warnings", []))
                
                # 2. 检查字体样式
                font_styles = self._check_font_styles(doc)
                result["details"]["font_styles"] = font_styles
                result["format_errors"].extend(font_styles.get("errors", []))
                result["format_warnings"].extend(font_styles.get("warnings", []))
                
                # 3. 检查段落格式
                paragraph_formats = self._check_paragraph_formats(doc)
                result["details"]["paragraph_formats"] = paragraph_formats
                result["format_errors"].extend(paragraph_formats.get("errors", []))
                result["format_warnings"].extend(paragraph_formats.get("warnings", []))
                
                # 4. 检查标题样式
                heading_styles = self._check_heading_styles(doc)
                result["details"]["heading_styles"] = heading_styles
                result["format_errors"].extend(heading_styles.get("errors", []))
                result["format_warnings"].extend(heading_styles.get("warnings", []))
                
                # 5. 检查目录
                toc_check = self._check_table_of_contents(doc)
                result["details"]["table_of_contents"] = toc_check
                result["format_warnings"].extend(toc_check.get("warnings", []))
                
                # 6. 检查页码
                page_numbers = self._check_page_numbers(doc)
                result["details"]["page_numbers"] = page_numbers
                result["format_errors"].extend(page_numbers.get("errors", []))
                result["format_warnings"].extend(page_numbers.get("warnings", []))
                
                # 7. 检查参考文献格式
                references_check = self._check_references(doc)
                result["details"]["references"] = references_check
                result["format_errors"].extend(references_check.get("errors", []))
                result["format_warnings"].extend(references_check.get("warnings", []))
                
                # 8. 检查图表格式
                figures_tables = self._check_figures_tables(doc)
                result["details"]["figures_tables"] = figures_tables
                result["format_errors"].extend(figures_tables.get("errors", []))
                result["format_warnings"].extend(figures_tables.get("warnings", []))
                
                # 更新通过状态
                if result["format_errors"] or result["structure_issues"]:
                    result["passed"] = False
                    
                return result
                
            finally:
                # 关闭文档
                doc.Close(False)
                
        except Exception as e:
            return {
                "document_path": doc_path,
                "document_name": Path(doc_path).name,
                "format_errors": [f"文档打开失败: {str(e)}"],
                "format_warnings": [],
                "structure_issues": [],
                "content_issues": [],
                "passed": False,
                "details": {}
            }
    
    def _check_page_setup(self, doc) -> Dict[str, Any]:
        """检查页面设置"""
        result = {"errors": [], "warnings": [], "details": {}}
        
        try:
            page_setup = doc.PageSetup
            
            # 获取实际值（转换为厘米）
            actual_top = page_setup.TopMargin / 28.35  # 磅转厘米
            actual_bottom = page_setup.BottomMargin / 28.35
            actual_left = page_setup.LeftMargin / 28.35
            actual_right = page_setup.RightMargin / 28.35
            
            result["details"]["actual_margins"] = {
                "top": round(actual_top, 2),
                "bottom": round(actual_bottom, 2),
                "left": round(actual_left, 2),
                "right": round(actual_right, 2)
            }
            
            # 从配置获取期望值
            expected_config = self.format_config.get("页面设置", {})
            expected_top = self._parse_cm(expected_config.get("上边距", "2.54cm"))
            expected_bottom = self._parse_cm(expected_config.get("下边距", "2.54cm"))
            expected_left = self._parse_cm(expected_config.get("左边距", "3.17cm"))
            expected_right = self._parse_cm(expected_config.get("右边距", "3.17cm"))
            
            result["details"]["expected_margins"] = {
                "top": expected_top,
                "bottom": expected_bottom,
                "left": expected_left,
                "right": expected_right
            }
            
            # 检查页边距
            if abs(actual_top - expected_top) > 0.1:
                result["errors"].append(f"上边距不符合规范：当前{actual_top:.2f}cm，要求{expected_top:.2f}cm")
                
            if abs(actual_bottom - expected_bottom) > 0.1:
                result["errors"].append(f"下边距不符合规范：当前{actual_bottom:.2f}cm，要求{expected_bottom:.2f}cm")
                
            if abs(actual_left - expected_left) > 0.1:
                result["errors"].append(f"左边距不符合规范：当前{actual_left:.2f}cm，要求{expected_left:.2f}cm")
                
            if abs(actual_right - expected_right) > 0.1:
                result["errors"].append(f"右边距不符合规范：当前{actual_right:.2f}cm，要求{expected_right:.2f}cm")
                
            # 检查纸张大小
            paper_size = page_setup.PaperSize
            expected_paper_size = expected_config.get("纸张大小", "A4")
            
            # A4纸张对应值为9
            if expected_paper_size == "A4" and paper_size != 9:
                result["errors"].append(f"纸张大小不符合规范：应为A4")
                
            result["details"]["paper_size"] = paper_size
            result["details"]["expected_paper_size"] = expected_paper_size
            
        except Exception as e:
            result["errors"].append(f"页面设置检查失败: {str(e)}")
            
        return result
    
    def _check_font_styles(self, doc) -> Dict[str, Any]:
        """检查字体样式"""
        result = {"errors": [], "warnings": [], "details": {"samples": []}}
        
        try:
            # 检查文档中的字体使用情况
            # 获取所有段落的字体信息
            paragraphs = doc.Paragraphs
            
            # 取样检查：标题、正文、其他
            sample_types = ["标题", "正文", "其他"]
            samples_taken = 0
            max_samples = 10
            
            for i in range(1, min(paragraphs.Count + 1, 50)):  # 最多检查50段
                if samples_taken >= max_samples:
                    break
                    
                para = paragraphs(i)
                if para.Range.Text.strip():  # 跳过空段落
                    font = para.Range.Font
                    
                    # 判断段落类型
                    para_type = "其他"
                    style_name = para.Style.NameLocal
                    
                    if "标题" in style_name or "Heading" in style_name:
                        para_type = "标题"
                    elif para.Range.Text.strip() and not para.Range.Text.strip().startswith(('•', '-', '·', '·', '▪')):
                        para_type = "正文"
                    
                    # 收集字体信息
                    font_info = {
                        "type": para_type,
                        "style": style_name,
                        "name_zh": font.NameFarEast,  # 中文字体
                        "name_ascii": font.NameAscii,  # ASCII字体
                        "size": font.Size,
                        "bold": font.Bold,
                        "italic": font.Italic,
                        "text_preview": para.Range.Text[:50].strip()
                    }
                    
                    result["details"]["samples"].append(font_info)
                    samples_taken += 1
                    
                    # 根据配置检查字体
                    font_config = self.format_config.get("字体规范", {})
                    size_config = self.format_config.get("字号规范", {})
                    
                    # 检查中文字体
                    if para_type == "标题":
                        expected_chinese = font_config.get("中文标题", "黑体")
                        if font_info["name_zh"] != expected_chinese:
                            result["errors"].append(f"标题中文字体不符合规范：当前{font_info['name_zh']}，要求{expected_chinese}")
                    
                    elif para_type == "正文":
                        expected_chinese = font_config.get("中文正文", "宋体")
                        if font_info["name_zh"] != expected_chinese:
                            result["warnings"].append(f"正文中文字体可能不符合规范：当前{font_info['name_zh']}，通常要求{expected_chinese}")
                    
                    # 检查英文字体
                    if font_info["name_ascii"]:
                        if para_type == "标题":
                            expected_english = font_config.get("英文标题", "Times New Roman")
                            if font_info["name_ascii"] != expected_english:
                                result["warnings"].append(f"标题英文字体可能不符合规范：当前{font_info['name_ascii']}，通常要求{expected_english}")
                    
                    # 检查字号
                    expected_size_str = size_config.get(para_type, "")
                    if expected_size_str:
                        expected_size = self._parse_font_size(expected_size_str)
                        if expected_size and abs(font_info["size"] - expected_size) > 0.5:
                            result["errors"].append(f"{para_type}字号不符合规范：当前{font_info['size']:.1f}磅，要求{expected_size:.1f}磅")
            
        except Exception as e:
            result["errors"].append(f"字体样式检查失败: {str(e)}")
            
        return result
    
    def _check_paragraph_formats(self, doc) -> Dict[str, Any]:
        """检查段落格式"""
        result = {"errors": [], "warnings": [], "details": {"samples": []}}
        
        try:
            paragraphs = doc.Paragraphs
            
            # 取样检查段落格式
            samples_taken = 0
            max_samples = 10
            
            for i in range(1, min(paragraphs.Count + 1, 50)):
                if samples_taken >= max_samples:
                    break
                    
                para = paragraphs(i)
                if para.Range.Text.strip():  # 跳过空段落
                    format_info = {
                        "line_spacing": para.LineSpacing if para.LineSpacing else 0,
                        "line_spacing_rule": para.LineSpacingRule,
                        "first_line_indent": para.FirstLineIndent,
                        "alignment": para.Alignment,
                        "space_before": para.SpaceBefore,
                        "space_after": para.SpaceAfter,
                        "text_preview": para.Range.Text[:50].strip()
                    }
                    
                    result["details"]["samples"].append(format_info)
                    samples_taken += 1
                    
                    # 检查行距
                    expected_line_spacing = self.format_config.get("段落格式", {}).get("行距", "1.5倍行距")
                    expected_spacing = self._parse_line_spacing(expected_line_spacing)
                    
                    if expected_spacing and format_info["line_spacing_rule"] == 0:  # 单倍行距
                        actual_multiple = format_info["line_spacing"] / 12.0  # 近似转换
                        if abs(actual_multiple - expected_spacing) > 0.1:
                            result["errors"].append(f"行距不符合规范：当前约{actual_multiple:.1f}倍，要求{expected_spacing:.1f}倍行距")
                    
                    # 检查首行缩进
                    expected_indent = self.format_config.get("段落格式", {}).get("首行缩进", "2字符")
                    expected_indent_pt = self._parse_indent_to_pt(expected_indent)
                    
                    if expected_indent_pt and abs(format_info["first_line_indent"] - expected_indent_pt) > 5:
                        result["errors"].append(f"首行缩进不符合规范：当前{format_info['first_line_indent']:.1f}磅，要求约{expected_indent_pt:.1f}磅")
            
        except Exception as e:
            result["errors"].append(f"段落格式检查失败: {str(e)}")
            
        return result
    
    def _check_heading_styles(self, doc) -> Dict[str, Any]:
        """检查标题样式"""
        result = {"errors": [], "warnings": [], "details": {"headings": []}}
        
        try:
            paragraphs = doc.Paragraphs
            
            for i in range(1, paragraphs.Count + 1):
                para = paragraphs(i)
                style_name = para.Style.NameLocal
                
                if "标题" in style_name or "Heading" in style_name:
                    heading_info = {
                        "text": para.Range.Text.strip(),
                        "style": style_name,
                        "level": self._get_heading_level(style_name),
                        "font": {
                            "name": para.Range.Font.NameFarEast,
                            "size": para.Range.Font.Size,
                            "bold": para.Range.Font.Bold
                        }
                    }
                    
                    result["details"]["headings"].append(heading_info)
            
            # 检查标题层级结构
            headings = result["details"]["headings"]
            if len(headings) > 0:
                # 检查是否有跳过层级
                prev_level = 0
                for heading in headings:
                    current_level = heading["level"]
                    if current_level > prev_level + 1 and prev_level > 0:
                        result["warnings"].append(f"标题层级跳级：'{heading['text']}' ({current_level}级) 前一级为{prev_level}级")
                    prev_level = current_level
                
                # 检查一级标题数量
                level1_count = sum(1 for h in headings if h["level"] == 1)
                if level1_count < 3:
                    result["warnings"].append(f"一级标题数量较少：当前{level1_count}个，建议至少3-5章")
            
        except Exception as e:
            result["errors"].append(f"标题样式检查失败: {str(e)}")
            
        return result
    
    def _check_table_of_contents(self, doc) -> Dict[str, Any]:
        """检查目录"""
        result = {"errors": [], "warnings": [], "details": {"exists": False}}
        
        try:
            # 检查是否有目录
            has_toc = False
            
            # 方法1：检查目录域
            for field in doc.Fields:
                if field.Type == 13:  # wdFieldTOC
                    has_toc = True
                    break
            
            # 方法2：检查包含"目录"的段落
            if not has_toc:
                for para in doc.Paragraphs:
                    if "目录" in para.Range.Text and para.Range.Text.strip() == "目录":
                        has_toc = True
                        break
            
            result["details"]["exists"] = has_toc
            
            if not has_toc:
                result["warnings"].append("文档中未发现目录，建议添加目录")
            
        except Exception as e:
            result["warnings"].append(f"目录检查失败: {str(e)}")
            
        return result
    
    def _check_page_numbers(self, doc) -> Dict[str, Any]:
        """检查页码"""
        result = {"errors": [], "warnings": [], "details": {"has_page_numbers": False}}
        
        try:
            # 检查页眉页脚中是否有页码
            has_page_numbers = False
            
            # 检查页脚
            for section in doc.Sections:
                for footer in [section.Footers(1), section.Footers(2)]:  # 主要页脚和首页不同
                    for field in footer.Range.Fields:
                        if field.Type == 33:  # wdFieldPage
                            has_page_numbers = True
                            break
                    if has_page_numbers:
                        break
                if has_page_numbers:
                    break
            
            result["details"]["has_page_numbers"] = has_page_numbers
            
            if not has_page_numbers:
                result["warnings"].append("文档中未发现页码，建议添加页码")
            
        except Exception as e:
            result["warnings"].append(f"页码检查失败: {str(e)}")
            
        return result
    
    def _check_references(self, doc) -> Dict[str, Any]:
        """检查参考文献"""
        result = {"errors": [], "warnings": [], "details": {"references": [], "count": 0}}
        
        try:
            # 查找参考文献部分
            in_references = False
            references = []
            
            for para in doc.Paragraphs:
                text = para.Range.Text.strip()
                
                # 检测参考文献标题
                if "参考文献" in text and len(text) < 20:
                    in_references = True
                    continue
                
                # 如果已经进入参考文献部分
                if in_references:
                    if text and re.match(r'^\[\d+\]', text):
                        references.append(text)
                    elif text and not text.startswith(('•', '-', '·')):
                        # 可能不是参考文献内容
                        pass
            
            result["details"]["references"] = references[:10]  # 只保留前10条
            result["details"]["count"] = len(references)
            
            # 检查参考文献数量
            if len(references) < 5:
                result["warnings"].append(f"参考文献数量较少：当前{len(references)}篇，建议至少10篇")
            
            # 检查参考文献格式
            for i, ref in enumerate(references[:5]):  # 检查前5条
                if not re.match(r'^\[\d+\]', ref.strip()):
                    result["errors"].append(f"参考文献格式错误：缺少正确序号格式 - '{ref[:30]}...'")
                
                if len(ref.strip()) < 20:
                    result["warnings"].append(f"参考文献内容可能过短：'{ref[:30]}...'")
                
                if not ref.strip().endswith(('.', '。')):
                    result["warnings"].append(f"参考文献应以句号结尾：'{ref[:30]}...'")
            
        except Exception as e:
            result["warnings"].append(f"参考文献检查失败: {str(e)}")
            
        return result
    
    def _check_figures_tables(self, doc) -> Dict[str, Any]:
        """检查图表格式"""
        result = {"errors": [], "warnings": [], "details": {"figures": 0, "tables": 0}}
        
        try:
            # 统计图片数量
            figures = 0
            for shape in doc.Shapes:
                if shape.Type == 13:  # msoPicture
                    figures += 1
            
            # 统计表格数量
            tables = 0
            for table in doc.Tables:
                tables += 1
            
            result["details"]["figures"] = figures
            result["details"]["tables"] = tables
            
            # 检查图表数量
            if figures == 0 and tables == 0:
                result["warnings"].append("文档中未发现图片或表格，建议添加图表以增强论文可读性")
            elif figures < 3:
                result["warnings"].append(f"图片数量较少：当前{figures}张，建议至少3-5张")
            
        except Exception as e:
            result["warnings"].append(f"图表检查失败: {str(e)}")
            
        return result
    
    def _get_heading_level(self, style_name: str) -> int:
        """获取标题级别"""
        # 简化判断
        if "标题 1" in style_name or "Heading 1" in style_name:
            return 1
        elif "标题 2" in style_name or "Heading 2" in style_name:
            return 2
        elif "标题 3" in style_name or "Heading 3" in style_name:
            return 3
        elif "标题 4" in style_name or "Heading 4" in style_name:
            return 4
        else:
            return 0
    
    def _parse_cm(self, cm_str: str) -> float:
        """解析厘米字符串"""
        match = re.search(r'([\d.]+)', cm_str)
        return float(match.group(1)) if match else 0.0
    
    def _parse_font_size(self, size_str: str) -> Optional[float]:
        """解析字号字符串"""
        match = re.search(r'([\d.]+)', size_str)
        if match:
            return float(match.group(1))
        return None
    
    def _parse_line_spacing(self, spacing_str: str) -> Optional[float]:
        """解析行距字符串"""
        match = re.search(r'([\d.]+)', spacing_str)
        return float(match.group(1)) if match else None
    
    def _parse_indent_to_pt(self, indent_str: str) -> Optional[float]:
        """解析缩进字符串为磅值"""
        match = re.search(r'([\d.]+)', indent_str)
        if match:
            value = float(match.group(1))
            # 简单转换：1字符 ≈ 10.5磅
            return value * 10.5
        return None
    
    def generate_format_report(self, check_result: Dict[str, Any], output_path: str = None) -> str:
        """
        生成格式检查报告
        
        参数：
            check_result: dict，检查结果
            output_path: str，输出文件路径
            
        返回：
            str，报告内容
        """
        doc_name = check_result.get("document_name", "未知文档")
        passed = check_result.get("passed", False)
        errors = check_result.get("format_errors", [])
        warnings = check_result.get("format_warnings", [])
        
        report_lines = [
            "=" * 60,
            f"格式检查报告 - {doc_name}",
            "=" * 60,
            f"检查结果: {'通过' if passed else '未通过'}",
            f"错误数量: {len(errors)}",
            f"警告数量: {len(warnings)}",
            ""
        ]
        
        if errors:
            report_lines.extend([
                "错误列表:",
                "-" * 40
            ])
            for i, error in enumerate(errors, 1):
                report_lines.append(f"{i}. {error}")
            report_lines.append("")
        
        if warnings:
            report_lines.extend([
                "警告列表:",
                "-" * 40
            ])
            for i, warning in enumerate(warnings, 1):
                report_lines.append(f"{i}. {warning}")
            report_lines.append("")
        
        # 添加详细信息摘要
        details = check_result.get("details", {})
        if details:
            report_lines.extend([
                "详细信息摘要:",
                "-" * 40
            ])
            
            # 页面设置
            if "page_setup" in details:
                page_details = details["page_setup"].get("details", {})
                if "actual_margins" in page_details:
                    margins = page_details["actual_margins"]
                    report_lines.append(f"页边距: 上{margins.get('top', 0):.1f}cm, 下{margins.get('bottom', 0):.1f}cm, "
                                      f"左{margins.get('left', 0):.1f}cm, 右{margins.get('right', 0):.1f}cm")
            
            # 标题信息
            if "heading_styles" in details:
                headings = details["heading_styles"].get("headings", [])
                report_lines.append(f"标题数量: {len(headings)}")
                
            # 图表信息
            if "figures_tables" in details:
                fig_details = details["figures_tables"].get("details", {})
                report_lines.append(f"图片数量: {fig_details.get('figures', 0)}, 表格数量: {fig_details.get('tables', 0)}")
            
            # 参考文献
            if "references" in details:
                ref_details = details["references"].get("details", {})
                report_lines.append(f"参考文献数量: {ref_details.get('count', 0)}")
        
        report_lines.extend([
            "",
            "=" * 60,
            "检查完成",
            "=" * 60
        ])
        
        report_content = "\n".join(report_lines)
        
        # 保存到文件
        if output_path:
            try:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
            except Exception as e:
                report_lines.append(f"\n报告保存失败: {str(e)}")
                report_content = "\n".join(report_lines)
        
        return report_content

# ============================================================
# 批量格式检查器
# ============================================================

class BatchFormatChecker:
    """批量格式检查器"""
    
    def __init__(self, format_config_path: str = None):
        """
        初始化批量格式检查器
        
        参数：
            format_config_path: str，格式规范配置文件路径
        """
        self.format_config = {}
        if format_config_path and Path(format_config_path).exists():
            with open(format_config_path, 'r', encoding='utf-8') as f:
                self.format_config = json.load(f)
        
        self.results = []
        
    def check_multiple_documents(self, doc_paths: List[str], output_dir: str = None) -> List[Dict[str, Any]]:
        """
        检查多个文档
        
        参数：
            doc_paths: list，文档路径列表
            output_dir: str，输出目录
            
        返回：
            list，所有文档的检查结果
        """
        self.results = []
        
        # 连接到Word
        word_connect = WordConnect()
        word_app = word_connect.word
        
        try:
            # 创建文档检查器
            checker = DocumentFormatChecker(word_app, self.format_config)
            
            for doc_path in doc_paths:
                try:
                    print(f"正在检查文档: {Path(doc_path).name}")
                    
                    # 检查单个文档
                    result = checker.check_document(doc_path)
                    self.results.append(result)
                    
                    # 生成报告
                    if output_dir:
                        report_name = f"format_check_{Path(doc_path).stem}.txt"
                        report_path = Path(output_dir) / report_name
                        checker.generate_format_report(result, str(report_path))
                    
                    print(f"  → 完成: {'通过' if result.get('passed', False) else '未通过'} "
                          f"({len(result.get('format_errors', []))}错误, "
                          f"{len(result.get('format_warnings', []))}警告)")
                    
                except Exception as e:
                    error_result = {
                        "document_path": doc_path,
                        "document_name": Path(doc_path).name,
                        "format_errors": [f"检查过程出错: {str(e)}"],
                        "format_warnings": [],
                        "passed": False
                    }
                    self.results.append(error_result)
                    print(f"  → 失败: {str(e)}")
            
            return self.results
            
        finally:
            # 关闭Word连接
            if word_app:
                try:
                    word_app.Quit()
                except:
                    pass
    
    def generate_summary_report(self, output_path: str = None) -> Dict[str, Any]:
        """
        生成汇总报告
        
        参数：
            output_path: str，输出文件路径
            
        返回：
            dict，汇总信息
        """
        if not self.results:
            return {"message": "没有检查结果"}
        
        total_docs = len(self.results)
        passed_docs = sum(1 for r in self.results if r.get("passed", False))
        failed_docs = total_docs - passed_docs
        
        total_errors = sum(len(r.get("format_errors", [])) for r in self.results)
        total_warnings = sum(len(r.get("format_warnings", [])) for r in self.results)
        
        summary = {
            "total_documents": total_docs,
            "passed_documents": passed_docs,
            "failed_documents": failed_docs,
            "total_errors": total_errors,
            "total_warnings": total_warnings,
            "pass_rate": (passed_docs / total_docs * 100) if total_docs > 0 else 0,
            "documents": [
                {
                    "name": r.get("document_name", "未知"),
                    "passed": r.get("passed", False),
                    "errors": len(r.get("format_errors", [])),
                    "warnings": len(r.get("format_warnings", []))
                }
                for r in self.results
            ]
        }
        
        # 生成报告文本
        report_lines = [
            "=" * 60,
            "批量格式检查汇总报告",
            "=" * 60,
            f"检查时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"文档总数: {total_docs}",
            f"通过文档: {passed_docs}",
            f"未通过文档: {failed_docs}",
            f"通过率: {summary['pass_rate']:.1f}%",
            f"总错误数: {total_errors}",
            f"总警告数: {total_warnings}",
            "",
            "文档详情:",
            "-" * 40
        ]
        
        for i, doc_info in enumerate(summary["documents"], 1):
            status = "[OK]" if doc_info["passed"] else "[FAIL]"
            report_lines.append(f"{i}. {status} {doc_info['name']} "
                              f"(错误: {doc_info['errors']}, 警告: {doc_info['warnings']})")
        
        report_lines.extend([
            "",
            "主要问题类型:",
            "-" * 40
        ])
        
        # 统计常见问题
        error_types = {}
        for result in self.results:
            for error in result.get("format_errors", []):
                # 简单分类
                if "边距" in error:
                    error_types["页边距问题"] = error_types.get("页边距问题", 0) + 1
                elif "字体" in error:
                    error_types["字体问题"] = error_types.get("字体问题", 0) + 1
                elif "字号" in error:
                    error_types["字号问题"] = error_types.get("字号问题", 0) + 1
                elif "行距" in error:
                    error_types["行距问题"] = error_types.get("行距问题", 0) + 1
                elif "缩进" in error:
                    error_types["缩进问题"] = error_types.get("缩进问题", 0) + 1
                else:
                    error_types["其他问题"] = error_types.get("其他问题", 0) + 1
        
        for problem_type, count in error_types.items():
            report_lines.append(f"- {problem_type}: {count}次")
        
        report_lines.extend([
            "",
            "=" * 60,
            "报告结束",
            "=" * 60
        ])
        
        report_content = "\n".join(report_lines)
        
        # 保存到文件
        if output_path:
            try:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
            except Exception as e:
                report_lines.append(f"\n报告保存失败: {str(e)}")
                report_content = "\n".join(report_lines)
        
        summary["report_content"] = report_content
        return summary

# ============================================================
# 快捷函数
# ============================================================

def check_document_format(doc_path: str, config_path: str = None) -> Dict[str, Any]:
    """
    检查单个文档格式
    
    参数：
        doc_path: str，文档路径
        config_path: str，格式配置文件路径
        
    返回：
        dict，检查结果
    """
    # 加载配置
    format_config = {}
    if config_path and Path(config_path).exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            format_config = json.load(f)
    
    # 创建检查器并检查
    checker = DocumentFormatChecker(format_config=format_config)
    return checker.check_document(doc_path)

def check_documents_batch(doc_paths: List[str], config_path: str = None, output_dir: str = None) -> Dict[str, Any]:
    """
    批量检查文档格式
    
    参数：
        doc_paths: list，文档路径列表
        config_path: str，格式配置文件路径
        output_dir: str，输出目录
        
    返回：
        dict，汇总结果
    """
    checker = BatchFormatChecker(config_path)
    results = checker.check_multiple_documents(doc_paths, output_dir)
    summary = checker.generate_summary_report()
    
    if output_dir:
        summary_path = Path(output_dir) / "batch_check_summary.txt"
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary.get("report_content", ""))
    
    return summary

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试格式检查模块...")
    
    try:
        import datetime
        
        # 测试配置
        config_path = "../config/formats/fujian_tech_college.json"
        
        # 创建测试文档路径
        test_doc = "C:\\Users\\曾金昌\\Desktop\\毕业论文_修改版.docx"
        
        if Path(test_doc).exists():
            print(f"测试文档: {Path(test_doc).name}")
            
            # 测试单个文档检查
            result = check_document_format(test_doc, config_path)
            print(f"[OK] 单个文档检查完成: {'通过' if result.get('passed', False) else '未通过'}")
            print(f"  错误: {len(result.get('format_errors', []))}个")
            print(f"  警告: {len(result.get('format_warnings', []))}个")
            
            # 生成报告
            checker = DocumentFormatChecker(format_config={})
            report = checker.generate_format_report(result)
            print(f"\n报告预览:")
            print(report[:500] + "..." if len(report) > 500 else report)
            
            print("\n测试完成！")
        else:
            print(f"测试文档不存在: {test_doc}")
            print("创建模拟测试...")
            
            # 模拟测试
            test_result = {
                "document_path": test_doc,
                "document_name": "测试文档.docx",
                "format_errors": [
                    "上边距不符合规范：当前2.8cm，要求2.54cm",
                    "正文字体不符合规范：当前微软雅黑，要求宋体"
                ],
                "format_warnings": [
                    "参考文献数量较少：当前3篇，建议至少10篇",
                    "文档中未发现目录，建议添加目录"
                ],
                "passed": False,
                "details": {
                    "page_setup": {
                        "details": {
                            "actual_margins": {
                                "top": 2.8,
                                "bottom": 2.5,
                                "left": 3.1,
                                "right": 3.1
                            }
                        }
                    }
                }
            }
            
            checker = DocumentFormatChecker()
            report = checker.generate_format_report(test_result)
            print(f"\n模拟测试报告:")
            print(report)
            
            print("\n模拟测试完成！")
            
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()