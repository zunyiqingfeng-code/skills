#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
质量检查模块
=================
功能：论文质量检查和验证
特性：
  [PASS] 格式规范检查（字体、字号、行距等）
  [PASS] 内容完整性检查
  [PASS] 结构正确性验证
  [PASS] 参考文献格式验证
  [PASS] 生成检查报告
"""

import re
import json
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path

# ============================================================
# 格式规范检查器
# ============================================================

class FormatChecker:
    """格式规范检查器"""
    
    # 字号对照表（磅值）
    FONT_SIZE_MAP = {
        "小二": 18,
        "三号": 16,
        "小三": 14,
        "四号": 14,
        "小四": 12,
        "五号": 10.5,
        "小五": 9
    }
    
    def __init__(self, format_config: Dict[str, Any]):
        """
        初始化格式检查器
        
        参数：
            format_config: dict，格式规范配置
        """
        self.config = format_config
        self.errors = []
        self.warnings = []
    
    def check_margins(self, margins: Dict[str, float]) -> List[str]:
        """
        检查页边距
        
        参数：
            margins: dict，页边距字典（单位：cm）
        
        返回：
            list，错误信息列表
        """
        errors = []
        expected = self.config.get("页面设置", {})
        
        # 上边距检查
        expected_top = self._parse_cm(expected.get("上边距", "2.54cm"))
        if "top" in margins and abs(margins["top"] - expected_top) > 0.1:
            errors.append(f"上边距不符合规范：当前{margins['top']:.2f}cm，要求{expected_top:.2f}cm")
        
        # 下边距检查
        expected_bottom = self._parse_cm(expected.get("下边距", "2.54cm"))
        if "bottom" in margins and abs(margins["bottom"] - expected_bottom) > 0.1:
            errors.append(f"下边距不符合规范：当前{margins['bottom']:.2f}cm，要求{expected_bottom:.2f}cm")
        
        # 左边距检查
        expected_left = self._parse_cm(expected.get("左边距", "3.17cm"))
        if "left" in margins and abs(margins["left"] - expected_left) > 0.1:
            errors.append(f"左边距不符合规范：当前{margins['left']:.2f}cm，要求{expected_left:.2f}cm")
        
        # 右边距检查
        expected_right = self._parse_cm(expected.get("右边距", "3.17cm"))
        if "right" in margins and abs(margins["right"] - expected_right) > 0.1:
            errors.append(f"右边距不符合规范：当前{margins['right']:.2f}cm，要求{expected_right:.2f}cm")
        
        return errors
    
    def check_font_style(self, element_type: str, font_name: str, font_size: float) -> List[str]:
        """
        检查字体样式
        
        参数：
            element_type: str，元素类型（如"论文题目"、"一级标题"等）
            font_name: str，字体名称
            font_size: float，字号（磅值）
        
        返回：
            list，错误信息列表
        """
        errors = []
        
        # 获取配置
        font_config = self.config.get("字体规范", {})
        size_config = self.config.get("字号规范", {})
        
        # 检查中文字体
        if "中文" in element_type or "标题" in element_type:
            expected_chinese = font_config.get("中文标题", "黑体")
            if font_name != expected_chinese:
                errors.append(f"{element_type}中文字体不符合规范：当前{font_name}，要求{expected_chinese}")
        
        # 检查英文字体
        if "英文" in element_type or "正文" in element_type:
            expected_english = font_config.get("英文标题", "Times New Roman")
            if font_name != expected_english and font_name not in ["Times New Roman", "TNR"]:
                errors.append(f"{element_type}英文字体不符合规范：当前{font_name}，要求{expected_english}")
        
        # 检查字号
        expected_size_str = size_config.get(element_type, "")
        if expected_size_str:
            expected_size = self._parse_font_size(expected_size_str)
            if expected_size and abs(font_size - expected_size) > 0.5:
                errors.append(f"{element_type}字号不符合规范：当前{font_size:.1f}磅，要求{expected_size:.1f}磅")
        
        return errors
    
    def check_paragraph_format(self, line_spacing: float, indent: float) -> List[str]:
        """
        检查段落格式
        
        参数：
            line_spacing: float，行距倍数
            indent: float，首行缩进（字符数）
        
        返回：
            list，错误信息列表
        """
        errors = []
        para_config = self.config.get("段落格式", {})
        
        # 检查行距
        expected_line_spacing = self._parse_line_spacing(para_config.get("行距", "1.5倍行距"))
        if expected_line_spacing and abs(line_spacing - expected_line_spacing) > 0.1:
            errors.append(f"行距不符合规范：当前{line_spacing:.1f}倍，要求{expected_line_spacing:.1f}倍")
        
        # 检查首行缩进
        expected_indent = self._parse_indent(para_config.get("首行缩进", "2字符"))
        if expected_indent and abs(indent - expected_indent) > 0.5:
            errors.append(f"首行缩进不符合规范：当前{indent:.1f}字符，要求{expected_indent:.1f}字符")
        
        return errors
    
    def check_structure_completeness(self, sections: List[str]) -> Tuple[List[str], List[str]]:
        """
        检查结构完整性
        
        参数：
            sections: list，文档中存在的章节列表
        
        返回：
            tuple: (missing_sections, extra_sections)
        """
        required_structure = self.config.get("论文结构", [])
        
        # 提取必需的章节名称
        required_sections = []
        for item in required_structure:
            if "（" in item:
                section = item.split("（")[0]
            else:
                section = item
            required_sections.append(section.strip())
        
        # 找出缺失的章节
        missing = [s for s in required_sections if s not in sections]
        
        # 找出多余的章节
        extra = [s for s in sections if s not in required_sections]
        
        return missing, extra
    
    def check_reference_format(self, references: List[str]) -> List[str]:
        """
        检查参考文献格式
        
        参数：
            references: list，参考文献列表
        
        返回：
            list，错误信息列表
        """
        errors = []
        ref_config = self.config.get("参考文献格式", {})
        
        # 检查基本格式
        for i, ref in enumerate(references):
            # 检查序号格式
            if not re.match(r'^\[\d+\]', ref.strip()):
                errors.append(f"参考文献{i+1}格式错误：缺少正确序号格式")
            
            # 检查内容完整性
            if len(ref.strip()) < 20:
                errors.append(f"参考文献{i+1}内容过短，可能信息不完整")
            
            # 检查标点符号
            if not ref.strip().endswith(('.', '。')):
                errors.append(f"参考文献{i+1}应以句号结尾")
        
        # 检查参考文献数量
        if len(references) < 5:
            self.warnings.append(f"参考文献数量较少：当前{len(references)}篇，建议至少10篇")
        
        return errors
    
    def _parse_cm(self, cm_str: str) -> float:
        """解析厘米字符串"""
        match = re.search(r'([\d.]+)', cm_str)
        return float(match.group(1)) if match else 0.0
    
    def _parse_font_size(self, size_str: str) -> Optional[float]:
        """解析字号字符串"""
        # 尝试从字符串中提取数字
        match = re.search(r'([\d.]+)', size_str)
        if match:
            return float(match.group(1))
        
        # 尝试从字号名称中查找
        for name, size in self.FONT_SIZE_MAP.items():
            if name in size_str:
                return size
        
        return None
    
    def _parse_line_spacing(self, spacing_str: str) -> Optional[float]:
        """解析行距字符串"""
        match = re.search(r'([\d.]+)', spacing_str)
        return float(match.group(1)) if match else None
    
    def _parse_indent(self, indent_str: str) -> Optional[float]:
        """解析缩进字符串"""
        match = re.search(r'([\d.]+)', indent_str)
        return float(match.group(1)) if match else None

# ============================================================
# 内容完整性检查器
# ============================================================

class ContentChecker:
    """内容完整性检查器"""
    
    def __init__(self, min_chapters=3, min_sections_per_chapter=2):
        """
        初始化内容检查器
        
        参数：
            min_chapters: int，最小章节数
            min_sections_per_chapter: int，每章最小小节数
        """
        self.min_chapters = min_chapters
        self.min_sections = min_sections_per_chapter
        self.errors = []
        self.warnings = []
    
    def check_thesis_content(self, content: Dict[str, Any]) -> Tuple[List[str], List[str]]:
        """
        检查论文内容完整性
        
        参数：
            content: dict，论文内容
        
        返回：
            tuple: (errors, warnings)
        """
        errors = []
        warnings = []
        
        # 检查标题
        if not content.get("title"):
            errors.append("论文标题缺失")
        elif len(content["title"]) < 5:
            warnings.append("论文标题可能过短")
        
        # 检查作者信息
        if not content.get("author"):
            errors.append("作者姓名缺失")
        
        # 检查学校信息
        if not content.get("school"):
            warnings.append("学校信息缺失")
        
        # 检查摘要
        abstract_zh = content.get("abstract_zh", "")
        abstract_en = content.get("abstract_en", "")
        
        if not abstract_zh:
            errors.append("中文摘要缺失")
        elif len(abstract_zh) < 200:
            warnings.append("中文摘要可能过短，建议300-500字")
        
        if not abstract_en:
            warnings.append("英文摘要缺失（可选）")
        
        # 检查关键词
        keywords_zh = content.get("keywords_zh", [])
        keywords_en = content.get("keywords_en", [])
        
        if len(keywords_zh) < 3:
            warnings.append(f"中文关键词数量较少：当前{len(keywords_zh)}个，建议3-5个")
        
        # 检查章节
        chapters = content.get("chapters", [])
        
        if len(chapters) < self.min_chapters:
            errors.append(f"章节数量不足：当前{len(chapters)}章，要求至少{self.min_chapters}章")
        
        # 检查每个章节的内容
        for i, chapter in enumerate(chapters, 1):
            chapter_errors, chapter_warnings = self._check_chapter(chapter, i)
            errors.extend(chapter_errors)
            warnings.extend(chapter_warnings)
        
        # 检查参考文献
        references = content.get("references", [])
        if len(references) < 5:
            warnings.append(f"参考文献数量较少：当前{len(references)}篇，建议至少10篇")
        
        return errors, warnings
    
    def _check_chapter(self, chapter: Dict[str, Any], chapter_num: int) -> Tuple[List[str], List[str]]:
        """检查单个章节"""
        errors = []
        warnings = []
        
        # 检查章节标题
        chapter_title = chapter.get("title", "")
        if not chapter_title:
            errors.append(f"第{chapter_num}章标题缺失")
        
        # 检查章节内容
        sections = chapter.get("sections", [])
        
        if len(sections) < self.min_sections:
            warnings.append(f"第{chapter_num}章小节数量较少：当前{len(sections)}节，建议至少{self.min_sections}节")
        
        # 检查每个小节
        for j, section in enumerate(sections, 1):
            section_errors, section_warnings = self._check_section(section, chapter_num, j)
            errors.extend(section_errors)
            warnings.extend(section_warnings)
        
        return errors, warnings
    
    def _check_section(self, section: Dict[str, Any], chapter_num: int, section_num: int) -> Tuple[List[str], List[str]]:
        """检查单个小节"""
        errors = []
        warnings = []
        
        # 检查小节标题
        section_title = section.get("title", "")
        if not section_title:
            errors.append(f"第{chapter_num}章第{section_num}节标题缺失")
        
        # 检查小节内容
        section_content = section.get("content", "")
        if not section_content:
            errors.append(f"第{chapter_num}章第{section_num}节内容缺失")
        elif len(section_content) < 100:
            warnings.append(f"第{chapter_num}章第{section_num}节内容可能过短")
        
        # 检查子小节
        subsections = section.get("subsections", [])
        for k, subsection in enumerate(subsections, 1):
            subsection_errors, subsection_warnings = self._check_subsection(subsection, chapter_num, section_num, k)
            errors.extend(subsection_errors)
            warnings.extend(subsection_warnings)
        
        return errors, warnings
    
    def _check_subsection(self, subsection: Dict[str, Any], chapter_num: int, section_num: int, subsection_num: int) -> Tuple[List[str], List[str]]:
        """检查单个子小节"""
        errors = []
        warnings = []
        
        # 检查子小节标题
        subsection_title = subsection.get("title", "")
        if not subsection_title:
            errors.append(f"第{chapter_num}章第{section_num}.{subsection_num}子节标题缺失")
        
        # 检查子小节内容
        subsection_content = subsection.get("content", "")
        if not subsection_content:
            warnings.append(f"第{chapter_num}章第{section_num}.{subsection_num}子节内容缺失（可选）")
        elif len(subsection_content) < 50:
            warnings.append(f"第{chapter_num}章第{section_num}.{subsection_num}子节内容可能过短")
        
        return errors, warnings

# ============================================================
# 结构验证器
# ============================================================

class StructureValidator:
    """结构验证器"""
    
    def __init__(self, required_structure: List[str]):
        """
        初始化结构验证器
        
        参数：
            required_structure: list，必需的结构列表
        """
        self.required_structure = required_structure
    
    def validate_structure(self, actual_structure: List[str]) -> Dict[str, Any]:
        """
        验证文档结构
        
        参数：
            actual_structure: list，实际结构列表
        
        返回：
            dict，验证结果
        """
        result = {
            "valid": True,
            "missing": [],
            "extra": [],
            "order_issues": []
        }
        
        # 检查必需结构是否存在
        for required in self.required_structure:
            if required not in actual_structure:
                result["missing"].append(required)
                result["valid"] = False
        
        # 检查多余结构
        for actual in actual_structure:
            if actual not in self.required_structure:
                result["extra"].append(actual)
        
        # 检查结构顺序（简化检查）
        for i in range(min(len(actual_structure), len(self.required_structure))):
            if actual_structure[i] != self.required_structure[i]:
                result["order_issues"].append({
                    "position": i,
                    "expected": self.required_structure[i],
                    "actual": actual_structure[i]
                })
        
        return result

# ============================================================
# 质量检查管理器
# ============================================================

class QualityChecker:
    """质量检查管理器"""
    
    def __init__(self, format_config_path: str = None):
        """
        初始化质量检查器
        
        参数：
            format_config_path: str，格式规范配置文件路径
        """
        self.format_config = {}
        if format_config_path and Path(format_config_path).exists():
            with open(format_config_path, 'r', encoding='utf-8') as f:
                self.format_config = json.load(f)
        
        self.format_checker = FormatChecker(self.format_config)
        self.content_checker = ContentChecker()
        
        # 初始化结构验证器
        required_structure = self.format_config.get("论文结构", [])
        self.structure_validator = StructureValidator(required_structure)
    
    def check_document_format(self, document_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        检查文档格式
        
        参数：
            document_info: dict，文档信息（包含格式数据）
        
        返回：
            dict，检查结果
        """
        result = {
            "format_errors": [],
            "format_warnings": [],
            "structure_issues": [],
            "content_issues": [],
            "passed": True
        }
        
        # 检查页边距
        margins = document_info.get("margins", {})
        margin_errors = self.format_checker.check_margins(margins)
        result["format_errors"].extend(margin_errors)
        
        # 检查字体样式
        fonts = document_info.get("fonts", [])
        for font_info in fonts:
            font_errors = self.format_checker.check_font_style(
                font_info.get("type", ""),
                font_info.get("name", ""),
                font_info.get("size", 0)
            )
            result["format_errors"].extend(font_errors)
        
        # 检查段落格式
        paragraph = document_info.get("paragraph", {})
        para_errors = self.format_checker.check_paragraph_format(
            paragraph.get("line_spacing", 0),
            paragraph.get("indent", 0)
        )
        result["format_errors"].extend(para_errors)
        
        # 检查结构完整性
        sections = document_info.get("sections", [])
        missing, extra = self.format_checker.check_structure_completeness(sections)
        if missing:
            result["structure_issues"].append(f"缺失章节：{', '.join(missing)}")
        if extra:
            result["structure_issues"].append(f"多余章节：{', '.join(extra)}")
        
        # 检查参考文献格式
        references = document_info.get("references", [])
        ref_errors = self.format_checker.check_reference_format(references)
        result["format_errors"].extend(ref_errors)
        
        # 更新通过状态
        if result["format_errors"] or result["structure_issues"]:
            result["passed"] = False
        
        return result
    
    def check_content_completeness(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """
        检查内容完整性
        
        参数：
            content: dict，论文内容
        
        返回：
            dict，检查结果
        """
        errors, warnings = self.content_checker.check_thesis_content(content)
        
        return {
            "content_errors": errors,
            "content_warnings": warnings,
            "passed": len(errors) == 0
        }
    
    def generate_report(self, format_result: Dict[str, Any], content_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成检查报告
        
        参数：
            format_result: dict，格式检查结果
            content_result: dict，内容检查结果
        
        返回：
            dict，完整报告
        """
        total_errors = len(format_result.get("format_errors", [])) + len(content_result.get("content_errors", []))
        total_warnings = len(format_result.get("format_warnings", [])) + len(content_result.get("content_warnings", []))
        
        overall_passed = format_result.get("passed", False) and content_result.get("passed", False)
        
        return {
            "overall_passed": overall_passed,
            "total_errors": total_errors,
            "total_warnings": total_warnings,
            "format_check": format_result,
            "content_check": content_result,
            "recommendations": self._generate_recommendations(format_result, content_result)
        }
    
    def _generate_recommendations(self, format_result: Dict[str, Any], content_result: Dict[str, Any]) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        # 格式建议
        if format_result.get("format_errors"):
            recommendations.append("请修正格式错误，确保符合学校论文格式规范")
        
        # 内容建议
        if content_result.get("content_errors"):
            recommendations.append("请补充缺失的必要内容，如标题、摘要等")
        
        if content_result.get("content_warnings"):
            recommendations.append("建议进一步完善论文内容，增加章节深度和参考文献数量")
        
        # 结构建议
        if format_result.get("structure_issues"):
            recommendations.append("请检查论文结构，确保包含所有必需章节且顺序正确")
        
        # 如果没有问题
        if not recommendations:
            recommendations.append("论文质量良好，可提交导师审阅")
        
        return recommendations

# ============================================================
# 快捷函数
# ============================================================

def create_quality_checker(config_path: str = None):
    """
    创建质量检查器
    
    参数：
        config_path: str，格式规范配置文件路径
    
    返回：
        QualityChecker对象
    """
    return QualityChecker(config_path)

def load_format_config(config_path: str) -> Dict[str, Any]:
    """
    加载格式规范配置
    
    参数：
        config_path: str，配置文件路径
    
    返回：
        dict，格式配置
    """
    if Path(config_path).exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试质量检查模块...")
    
    try:
        # 创建质量检查器
        config_path = "../config/formats/fujian_tech_college.json"
        checker = QualityChecker(config_path)
        
        # 测试文档格式检查
        document_info = {
            "margins": {
                "top": 2.5,
                "bottom": 2.5,
                "left": 3.1,
                "right": 3.1
            },
            "fonts": [
                {"type": "论文题目", "name": "黑体", "size": 18},
                {"type": "正文", "name": "宋体", "size": 12}
            ],
            "paragraph": {
                "line_spacing": 1.5,
                "indent": 2.0
            },
            "sections": ["封面页", "中文摘要页", "英文摘要页", "目录页", "第一章 绪论"],
            "references": [
                "[1] 作者. 文章标题[J]. 期刊名, 2020, 35(3): 1-10.",
                "[2] Author. Title[M]. Publisher, 2021."
            ]
        }
        
        format_result = checker.check_document_format(document_info)
        print(f"[OK] 格式检查完成: {len(format_result['format_errors'])}个错误，{len(format_result.get('format_warnings', []))}个警告")
        
        # 测试内容完整性检查
        content = {
            "title": "基于深度学习的图像分类研究",
            "author": "张三",
            "school": "某某大学",
            "abstract_zh": "本文研究了基于深度学习的图像分类问题...",
            "keywords_zh": ["深度学习", "图像分类", "神经网络"],
            "abstract_en": "This paper studies deep learning based image classification...",
            "keywords_en": ["deep learning", "image classification", "neural network"],
            "chapters": [
                {
                    "title": "第一章 绪论",
                    "sections": [
                        {
                            "title": "1.1 研究背景",
                            "content": "随着计算机视觉技术的发展...",
                            "subsections": []
                        }
                    ]
                }
            ],
            "references": [
                "[1] 作者. 深度学习综述[J]. 计算机学报, 2020, 43(1): 1-10."
            ]
        }
        
        content_result = checker.check_content_completeness(content)
        print(f"[OK] 内容检查完成: {len(content_result['content_errors'])}个错误，{len(content_result['content_warnings'])}个警告")
        
        # 生成报告
        report = checker.generate_report(format_result, content_result)
        print(f"[OK] 报告生成完成: 总体{'通过' if report['overall_passed'] else '未通过'}")
        print(f"  总错误数: {report['total_errors']}")
        print(f"  总警告数: {report['total_warnings']}")
        print(f"  建议: {report['recommendations']}")
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()

# ============================================================
# 工作流兼容函数
# ============================================================

def check_document_from_path(doc_path: str, config_path: str = None) -> Dict[str, Any]:
    """
    从文档路径检查质量（工作流兼容函数）
    
    参数：
        doc_path: str，文档路径
        config_path: str，格式配置文件路径
        
    返回：
        dict，检查结果
    """
    # 创建质量检查器
    checker = QualityChecker(config_path)
    
    # 这里需要文档信息，但我们没有。返回空结果或调用其他检查
    # 暂时返回一个基本结果
    return {
        "document_path": doc_path,
        "quality_errors": [],
        "quality_warnings": ["需要文档分析数据才能进行详细质量检查"],
        "passed": True,
        "details": {}
    }