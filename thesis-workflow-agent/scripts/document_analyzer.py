#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
文档分析器模块
==================
功能：分析Word文档结构、格式和内容，为毕业论文编辑提供基础数据
特性：
  [PASS] 文档结构解析（章节、标题层级）
  [PASS] 格式信息提取（字体、字号、样式）
  [PASS] 内容统计（字数、页数估计）
  [PASS] 格式规范对比分析
  [PASS] 生成详细分析报告
"""

import re
import json
import os
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

# ============================================================
# 文档分析器
# ============================================================

class DocumentAnalyzer:
    """Word文档分析器"""
    
    def __init__(self, doc_path: str = None, format_config_path: str = None):
        """
        初始化文档分析器
        
        参数：
            doc_path: str，Word文档路径
            format_config_path: str，格式规范配置文件路径
        """
        self.doc_path = doc_path
        self.document = None
        self.format_config = {}
        self.analysis_result = {}
        
        if doc_path:
            self.load_document(doc_path)
        
        if format_config_path:
            self.load_format_config(format_config_path)
    
    def load_document(self, doc_path: str):
        """
        加载Word文档
        
        参数：
            doc_path: str，文档路径
        """
        if not os.path.exists(doc_path):
            raise FileNotFoundError(f"文档不存在: {doc_path}")
        
        self.doc_path = doc_path
        try:
            self.document = Document(doc_path)
        except Exception as e:
            raise Exception(f"文档加载失败: {e}")
    
    def load_format_config(self, config_path: str):
        """
        加载格式规范配置
        
        参数：
            config_path: str，配置文件路径
        """
        if not os.path.exists(config_path):
            # 尝试加载默认配置
            default_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "config", "formats", "fujian_tech_college.json"
            )
            if os.path.exists(default_path):
                config_path = default_path
            else:
                print(f"警告: 格式配置文件不存在: {config_path}")
                return
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.format_config = json.load(f)
        except Exception as e:
            print(f"警告: 格式配置加载失败: {e}")
    
    def analyze(self) -> Dict[str, Any]:
        """
        执行文档分析
        
        返回：
            dict，分析结果
        """
        if self.document is None:
            raise ValueError("未加载文档")
        
        self.analysis_result = {
            "basic_info": self._analyze_basic_info(),
            "structure": self._analyze_structure(),
            "format_info": self._analyze_format(),
            "content_stats": self._analyze_content_stats(),
            "format_comparison": self._compare_with_format_spec(),
            "issues": []
        }
        
        # 识别潜在问题
        self.analysis_result["issues"] = self._identify_issues()
        
        return self.analysis_result
    
    def _analyze_basic_info(self) -> Dict[str, Any]:
        """分析文档基本信息"""
        info = {
            "file_path": self.doc_path,
            "file_name": os.path.basename(self.doc_path),
            "file_size_bytes": os.path.getsize(self.doc_path) if os.path.exists(self.doc_path) else 0,
            "sections_count": len(self.document.sections),
            "paragraphs_count": len(self.document.paragraphs),
            "tables_count": len(self.document.tables),
            "images_count": self._count_images(),
            "created_time": None,
            "modified_time": None
        }
        
        # 尝试获取文件时间信息
        try:
            stat_info = os.stat(self.doc_path)
            info["created_time"] = stat_info.st_ctime
            info["modified_time"] = stat_info.st_mtime
        except:
            pass
        
        return info
    
    def _count_images(self) -> int:
        """统计文档中的图片数量"""
        count = 0
        for paragraph in self.document.paragraphs:
            for run in paragraph.runs:
                if run._element.xpath('.//pic:pic'):
                    count += 1
        return count
    
    def _analyze_structure(self) -> Dict[str, Any]:
        """分析文档结构"""
        structure = {
            "headings": [],
            "paragraphs_by_style": {},
            "table_of_contents": [],
            "chapters": []
        }
        
        # 分析段落样式
        style_counter = {}
        for para in self.document.paragraphs:
            style_name = para.style.name
            style_counter[style_name] = style_counter.get(style_name, 0) + 1
            
            # 识别标题
            if style_name.startswith('Heading') or '标题' in style_name:
                heading_level = 0
                try:
                    if 'Heading' in style_name:
                        heading_level = int(style_name.replace('Heading', '').strip())
                    elif '标题' in style_name:
                        heading_level = int(re.search(r'\d+', style_name).group())
                except:
                    pass
                
                if heading_level > 0:
                    structure["headings"].append({
                        "text": para.text[:100],  # 截断长标题
                        "level": heading_level,
                        "style": style_name,
                        "index": len(structure["headings"])
                    })
        
        structure["paragraphs_by_style"] = style_counter
        
        # 提取章节结构（基于标题）
        chapters = []
        current_chapter = None
        current_section = None
        
        for heading in structure["headings"]:
            level = heading["level"]
            text = heading["text"]
            
            if level == 1:
                # 新章节
                if current_chapter:
                    chapters.append(current_chapter)
                current_chapter = {
                    "title": text,
                    "level": 1,
                    "sections": []
                }
                current_section = None
            elif level == 2 and current_chapter:
                # 新小节
                current_section = {
                    "title": text,
                    "level": 2,
                    "subsections": []
                }
                current_chapter["sections"].append(current_section)
            elif level == 3 and current_section:
                # 新子小节
                current_section["subsections"].append({
                    "title": text,
                    "level": 3
                })
        
        if current_chapter:
            chapters.append(current_chapter)
        
        structure["chapters"] = chapters
        
        # 估计目录（基于标题）
        structure["table_of_contents"] = [
            {
                "level": h["level"],
                "title": h["text"],
                "page_estimated": self._estimate_page_number(h["index"])
            }
            for h in structure["headings"][:20]  # 限制数量
        ]
        
        return structure
    
    def _estimate_page_number(self, heading_index: int) -> int:
        """估计标题所在页码（基于位置）"""
        total_paragraphs = len(self.document.paragraphs)
        if total_paragraphs == 0:
            return 1
        
        # 简单估计：每40个段落一页
        return max(1, int((heading_index / total_paragraphs) * (total_paragraphs / 40)) + 1)
    
    def _analyze_format(self) -> Dict[str, Any]:
        """分析文档格式信息"""
        format_info = {
            "fonts": [],
            "paragraph_formats": [],
            "styles_used": [],
            "section_formats": []
        }
        
        # 抽样分析部分段落
        sample_size = min(100, len(self.document.paragraphs))
        sample_indices = set()
        import random
        if sample_size < len(self.document.paragraphs):
            sample_indices = set(random.sample(range(len(self.document.paragraphs)), sample_size))
        else:
            sample_indices = set(range(len(self.document.paragraphs)))
        
        # 添加标题段落
        for i, para in enumerate(self.document.paragraphs):
            if para.style.name.startswith('Heading') or '标题' in para.style.name:
                sample_indices.add(i)
        
        # 分析抽样段落
        for i in list(sample_indices)[:50]:  # 限制分析数量
            if i >= len(self.document.paragraphs):
                continue
                
            para = self.document.paragraphs[i]
            if not para.text.strip():
                continue
            
            # 字体信息
            if para.runs:
                run = para.runs[0]
                font_info = {
                    "paragraph_idx": i,
                    "text_sample": para.text[:50],
                    "style_name": para.style.name,
                    "font_name_ascii": run.font.name,
                    "font_name_eastasia": None,
                    "font_size_pt": run.font.size.pt if run.font.size else None,
                    "bold": run.font.bold,
                    "italic": run.font.italic,
                    "underline": run.font.underline
                }
                
                # 尝试获取中文字体
                try:
                    r = run._element.rPr
                    if r is not None:
                        fonts = r.find(qn('w:eastAsia'))
                        if fonts is not None:
                            font_info["font_name_eastasia"] = fonts.attrib.get(qn('w:val'))
                except:
                    pass
                
                format_info["fonts"].append(font_info)
            
            # 段落格式
            pf = para.paragraph_format
            para_format = {
                "paragraph_idx": i,
                "alignment": str(pf.alignment) if pf.alignment else None,
                "first_line_indent": pf.first_line_indent.pt if pf.first_line_indent else None,
                "left_indent": pf.left_indent.pt if pf.left_indent else None,
                "right_indent": pf.right_indent.pt if pf.right_indent else None,
                "space_before": pf.space_before.pt if pf.space_before else None,
                "space_after": pf.space_after.pt if pf.space_after else None,
                "line_spacing": pf.line_spacing if pf.line_spacing else None,
                "line_spacing_rule": str(pf.line_spacing_rule) if pf.line_spacing_rule else None
            }
            format_info["paragraph_formats"].append(para_format)
        
        # 收集使用的样式
        style_counter = {}
        for para in self.document.paragraphs:
            style_name = para.style.name
            style_counter[style_name] = style_counter.get(style_name, 0) + 1
        
        format_info["styles_used"] = [
            {"style_name": name, "count": count}
            for name, count in sorted(style_counter.items(), key=lambda x: x[1], reverse=True)
        ]
        
        return format_info
    
    def _analyze_content_stats(self) -> Dict[str, Any]:
        """分析内容统计"""
        stats = {
            "total_characters": 0,
            "total_words": 0,
            "total_paragraphs": len(self.document.paragraphs),
            "total_headings": 0,
            "average_paragraph_length": 0,
            "longest_paragraph": {"text": "", "length": 0},
            "shortest_paragraph": {"text": "", "length": float('inf')},
            "section_counts": {
                "level1": 0,
                "level2": 0,
                "level3": 0
            }
        }
        
        char_count = 0
        word_count = 0
        para_lengths = []
        
        for para in self.document.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # 字数统计（中文字符+英文单词）
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
            english_words = len(re.findall(r'\b[a-zA-Z]+\b', text))
            other_chars = len(text) - chinese_chars - english_words
            
            para_char_count = len(text)
            para_word_count = chinese_chars + english_words
            
            char_count += para_char_count
            word_count += para_word_count
            para_lengths.append(para_word_count)
            
            # 更新最长/最短段落
            if para_word_count > stats["longest_paragraph"]["length"]:
                stats["longest_paragraph"] = {"text": text[:100], "length": para_word_count}
            if 0 < para_word_count < stats["shortest_paragraph"]["length"]:
                stats["shortest_paragraph"] = {"text": text[:100], "length": para_word_count}
            
            # 统计标题
            style_name = para.style.name
            if style_name.startswith('Heading') or '标题' in style_name:
                stats["total_headings"] += 1
                if '1' in style_name:
                    stats["section_counts"]["level1"] += 1
                elif '2' in style_name:
                    stats["section_counts"]["level2"] += 1
                elif '3' in style_name:
                    stats["section_counts"]["level3"] += 1
        
        stats["total_characters"] = char_count
        stats["total_words"] = word_count
        
        if para_lengths:
            stats["average_paragraph_length"] = sum(para_lengths) / len(para_lengths)
        
        # 估计页数（按每页500字估算）
        stats["estimated_pages"] = max(1, int(word_count / 500))
        
        return stats
    
    def _compare_with_format_spec(self) -> Dict[str, Any]:
        """与格式规范对比"""
        if not self.format_config:
            return {"available": False, "message": "未加载格式规范"}
        
        comparison = {
            "available": True,
            "font_comparison": [],
            "size_comparison": [],
            "structure_comparison": []
        }
        
        # 字体规范对比
        font_spec = self.format_config.get("字体规范", {})
        size_spec = self.format_config.get("字号规范", {})
        structure_spec = self.format_config.get("论文结构", [])
        
        # 收集文档中使用的字体
        font_usage = {}
        for font_info in self.analysis_result.get("format_info", {}).get("fonts", []):
            font_name = font_info.get("font_name_eastasia") or font_info.get("font_name_ascii")
            if font_name:
                font_usage[font_name] = font_usage.get(font_name, 0) + 1
        
        # 对比字体
        for font_type, expected_font in font_spec.items():
            comparison["font_comparison"].append({
                "element": font_type,
                "expected": expected_font,
                "actual": font_usage,
                "matches": expected_font in font_usage
            })
        
        # 对比字号（简化）
        for size_type, expected_size in size_spec.items():
            comparison["size_comparison"].append({
                "element": size_type,
                "expected": expected_size,
                "note": "需要更详细的分析"
            })
        
        # 对比结构
        actual_sections = [h["text"] for h in self.analysis_result.get("structure", {}).get("headings", [])]
        comparison["structure_comparison"] = {
            "expected_structure": structure_spec[:10],  # 限制显示数量
            "actual_headings": actual_sections[:10]
        }
        
        return comparison
    
    def _identify_issues(self) -> List[Dict[str, Any]]:
        """识别潜在问题"""
        issues = []
        
        # 检查基本结构
        structure = self.analysis_result.get("structure", {})
        headings = structure.get("headings", [])
        
        if not headings:
            issues.append({
                "type": "structure",
                "severity": "high",
                "description": "文档中没有找到标题，可能缺少章节结构",
                "suggestion": "请添加章、节标题，并应用正确的标题样式"
            })
        else:
            # 检查标题层级连续性
            levels = [h["level"] for h in headings]
            for i in range(1, len(levels)):
                if levels[i] > levels[i-1] + 1:
                    issues.append({
                        "type": "structure",
                        "severity": "medium",
                        "description": f"标题层级跳变：{headings[i-1]['text']} -> {headings[i]['text']}",
                        "suggestion": "标题层级应该连续（如1→1.1→1.1.1）"
                    })
        
        # 检查段落长度
        stats = self.analysis_result.get("content_stats", {})
        avg_len = stats.get("average_paragraph_length", 0)
        if avg_len > 200:
            issues.append({
                "type": "content",
                "severity": "low",
                "description": f"段落平均长度较长（{avg_len:.1f}字），可能影响可读性",
                "suggestion": "建议将长段落拆分为多个小段落"
            })
        elif avg_len < 20:
            issues.append({
                "type": "content",
                "severity": "medium",
                "description": f"段落平均长度较短（{avg_len:.1f}字），内容可能不够充实",
                "suggestion": "建议合并相关短段落，充实内容"
            })
        
        # 检查标题数量
        section_counts = stats.get("section_counts", {})
        if section_counts.get("level1", 0) < 3:
            issues.append({
                "type": "structure",
                "severity": "medium",
                "description": f"一级标题数量较少（{section_counts.get('level1', 0)}个），论文结构可能不完整",
                "suggestion": "标准论文通常包含3-5个主要章节"
            })
        
        return issues
    
    def generate_report(self, output_path: str = None) -> str:
        """
        生成分析报告
        
        参数：
            output_path: str，报告输出路径（.txt或.md）
        
        返回：
            str，报告内容
        """
        if not self.analysis_result:
            self.analyze()
        
        report_lines = []
        report_lines.append("# Word文档分析报告")
        report_lines.append(f"文档: {self.analysis_result['basic_info']['file_name']}")
        report_lines.append(f"分析时间: {self._get_current_time()}")
        report_lines.append("")
        
        # 基本信息
        report_lines.append("## 1. 基本信息")
        basic = self.analysis_result["basic_info"]
        report_lines.append(f"- 文件大小: {basic['file_size_bytes']:,} 字节")
        report_lines.append(f"- 段落数量: {basic['paragraphs_count']}")
        report_lines.append(f"- 表格数量: {basic['tables_count']}")
        report_lines.append(f"- 图片数量: {basic['images_count']}")
        report_lines.append("")
        
        # 内容统计
        report_lines.append("## 2. 内容统计")
        stats = self.analysis_result["content_stats"]
        report_lines.append(f"- 总字符数: {stats['total_characters']:,}")
        report_lines.append(f"- 总字数: {stats['total_words']:,}")
        report_lines.append(f"- 段落平均长度: {stats['average_paragraph_length']:.1f} 字")
        report_lines.append(f"- 估计页数: {stats['estimated_pages']}")
        report_lines.append(f"- 一级标题: {stats['section_counts']['level1']}")
        report_lines.append(f"- 二级标题: {stats['section_counts']['level2']}")
        report_lines.append(f"- 三级标题: {stats['section_counts']['level3']}")
        report_lines.append("")
        
        # 结构分析
        report_lines.append("## 3. 结构分析")
        structure = self.analysis_result["structure"]
        if structure["headings"]:
            report_lines.append("### 标题结构")
            for heading in structure["headings"][:20]:  # 限制显示数量
                indent = "  " * (heading["level"] - 1)
                report_lines.append(f"{indent}- [{heading['level']}] {heading['text']}")
        else:
            report_lines.append("未发现标题结构")
        report_lines.append("")
        
        # 格式分析
        report_lines.append("## 4. 格式分析")
        format_info = self.analysis_result["format_info"]
        if format_info["styles_used"]:
            report_lines.append("### 使用的样式")
            for style in format_info["styles_used"][:10]:
                report_lines.append(f"- {style['style_name']}: {style['count']} 处")
        report_lines.append("")
        
        # 问题识别
        report_lines.append("## 5. 问题识别")
        issues = self.analysis_result["issues"]
        if issues:
            for i, issue in enumerate(issues, 1):
                report_lines.append(f"### 问题 {i}: {issue['type'].upper()} ({issue['severity']})")
                report_lines.append(f"描述: {issue['description']}")
                report_lines.append(f"建议: {issue['suggestion']}")
                report_lines.append("")
        else:
            report_lines.append("未发现重大问题")
        report_lines.append("")
        
        # 格式规范对比
        report_lines.append("## 6. 格式规范对比")
        comparison = self.analysis_result["format_comparison"]
        if comparison["available"]:
            report_lines.append("已加载格式规范，详细对比请查看分析结果")
        else:
            report_lines.append("未加载格式规范，无法进行对比")
        
        report_content = "\n".join(report_lines)
        
        # 保存报告
        if output_path:
            try:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                print(f"报告已保存: {output_path}")
            except Exception as e:
                print(f"报告保存失败: {e}")
        
        return report_content
    
    def _get_current_time(self) -> str:
        """获取当前时间字符串"""
        import datetime
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ============================================================
# 快捷函数
# ============================================================

def analyze_document(doc_path: str, config_path: str = None) -> Dict[str, Any]:
    """
    快速分析文档
    
    参数：
        doc_path: str，文档路径
        config_path: str，格式规范配置文件路径
    
    返回：
        dict，分析结果
    """
    analyzer = DocumentAnalyzer(doc_path, config_path)
    return analyzer.analyze()

def generate_analysis_report(doc_path: str, output_path: str = None, config_path: str = None) -> str:
    """
    生成分析报告
    
    参数：
        doc_path: str，文档路径
        output_path: str，报告输出路径
        config_path: str，格式规范配置文件路径
    
    返回：
        str，报告内容
    """
    analyzer = DocumentAnalyzer(doc_path, config_path)
    analyzer.analyze()
    return analyzer.generate_report(output_path)

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试文档分析器模块...")
    
    try:
        # 测试文件路径（使用示例文档）
        test_doc = os.path.join(os.path.dirname(__file__), "..", "..", "Desktop", "毕业论文_修改版.docx")
        
        if os.path.exists(test_doc):
            print(f"分析文档: {test_doc}")
            
            # 创建分析器
            analyzer = DocumentAnalyzer(test_doc)
            
            # 执行分析
            result = analyzer.analyze()
            
            print(f"[OK] 文档分析完成")
            print(f"  基本信息: {result['basic_info']['paragraphs_count']}段落, {result['basic_info']['tables_count']}表格")
            print(f"  内容统计: {result['content_stats']['total_words']}字, 估计{result['content_stats']['estimated_pages']}页")
            print(f"  结构分析: {len(result['structure']['headings'])}个标题")
            print(f"  发现问题: {len(result['issues'])}个")
            
            # 生成报告
            report = analyzer.generate_report("document_analysis_report.md")
            print(f"[OK] 报告生成完成")
            
        else:
            print(f"测试文档不存在: {test_doc}")
            print("使用内置示例...")
            
            # 创建测试文档
            from docx import Document
            test_doc = "test_document.docx"
            doc = Document()
            doc.add_heading("测试文档", 0)
            doc.add_paragraph("这是一个测试文档，用于验证文档分析器功能。")
            doc.add_heading("第一章 绪论", 1)
            doc.add_paragraph("这是第一章的内容。")
            doc.add_heading("1.1 研究背景", 2)
            doc.add_paragraph("这是研究背景的介绍。")
            doc.save(test_doc)
            
            # 分析测试文档
            analyzer = DocumentAnalyzer(test_doc)
            result = analyzer.analyze()
            
            print(f"[OK] 测试文档分析完成")
            print(f"  段落数: {result['basic_info']['paragraphs_count']}")
            print(f"  标题数: {len(result['structure']['headings'])}")
            
            # 清理测试文件
            import os
            if os.path.exists(test_doc):
                os.remove(test_doc)
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()