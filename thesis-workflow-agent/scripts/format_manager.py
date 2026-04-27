#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
格式管理器模块
=================
功能：加载和应用论文格式规范，提供字体、段落、页面等格式设置
特性：
  [PASS] 加载JSON格式规范配置文件
  [PASS] 应用字体、字号、行距、页边距等格式
  [PASS] 标题样式自动设置
  [PASS] 页面设置和段落格式
  [PASS] 支持多学校格式规范
"""

import json
import os
import re
from word_connect import cm_to_pt, pt_to_twips

# ============================================================
# 格式规范解析器
# ============================================================

class FormatSpec:
    """格式规范类，封装格式配置"""
    
    def __init__(self, format_data):
        """
        初始化格式规范
        
        参数：
            format_data: dict，格式规范数据
        """
        self.data = format_data
        self._parse_format_data()
    
    def _parse_format_data(self):
        """解析格式数据，提取数值"""
        # 解析页边距
        self.margins = {}
        if "页面设置" in self.data:
            margins = self.data["页面设置"]
            for key, value in margins.items():
                if isinstance(value, str) and "cm" in value:
                    # 提取数字部分
                    match = re.search(r"([\d\.]+)", value)
                    if match:
                        self.margins[key] = float(match.group(1))
                elif isinstance(value, (int, float)):
                    self.margins[key] = value
        
        # 解析字号规范
        self.font_sizes = {}
        if "字号规范" in self.data:
            for key, value in self.data["字号规范"].items():
                match = re.search(r"([\d\.]+)", str(value))
                if match:
                    self.font_sizes[key] = float(match.group(1))
        
        # 解析字体规范
        self.fonts = self.data.get("字体规范", {})
        
        # 解析段落格式
        self.paragraph_format = self.data.get("段落格式", {})
        
        # 解析标题样式
        self.heading_styles = self.data.get("标题样式", {})
    
    def get_margin_pt(self, margin_name, default_cm=2.54):
        """
        获取页边距（单位：磅）
        
        参数：
            margin_name: str，边距名称（上边距、下边距等）
            default_cm: float，默认值（厘米）
        
        返回：
            float，页边距（磅）
        """
        if margin_name in self.margins:
            return cm_to_pt(self.margins[margin_name])
        return cm_to_pt(default_cm)
    
    def get_font_size(self, element_name, default_pt=12):
        """
        获取字体大小（单位：磅）
        
        参数：
            element_name: str，元素名称（论文题目、一级标题等）
            default_pt: float，默认值（磅）
        
        返回：
            float，字体大小（磅）
        """
        return self.font_sizes.get(element_name, default_pt)
    
    def get_font_name(self, font_type, language="zh"):
        """
        获取字体名称
        
        参数：
            font_type: str，字体类型（中文标题、正文中文等）
            language: str，语言（zh中文，en英文）
        
        返回：
            str，字体名称
        """
        if language == "zh":
            key_map = {
                "title": "中文标题",
                "body": "正文中文",
                "heading": "中文标题",
                "caption": "图表标题",
                "reference": "参考文献"
            }
        else:
            key_map = {
                "title": "英文标题",
                "body": "正文英文",
                "heading": "英文标题",
                "caption": "图表标题",
                "reference": "参考文献"
            }
        
        font_key = key_map.get(font_type, "正文中文" if language == "zh" else "正文英文")
        return self.fonts.get(font_key, "宋体" if language == "zh" else "Times New Roman")
    
    def get_line_spacing(self):
        """获取行距倍数"""
        spacing_str = self.paragraph_format.get("行距", "1.5倍行距")
        match = re.search(r"([\d\.]+)", spacing_str)
        return float(match.group(1)) if match else 1.5
    
    def get_first_line_indent(self):
        """获取首行缩进（字符数）"""
        indent_str = self.paragraph_format.get("首行缩进", "2字符")
        match = re.search(r"([\d\.]+)", indent_str)
        return float(match.group(1)) if match else 2
    
    def get_alignment(self, element_type="body"):
        """获取对齐方式"""
        if element_type == "heading":
            align_str = self.paragraph_format.get("标题对齐", "居中或左对齐")
            return "center" if "居中" in align_str else "left"
        else:
            align_str = self.paragraph_format.get("对齐方式", "两端对齐")
            align_map = {
                "两端对齐": "justify",
                "左对齐": "left",
                "居中": "center",
                "右对齐": "right"
            }
            return align_map.get(align_str, "justify")

# ============================================================
# 格式管理器
# ============================================================

class FormatManager:
    """格式管理器，应用格式规范到Word文档"""
    
    def __init__(self, format_spec=None):
        """
        初始化格式管理器
        
        参数：
            format_spec: FormatSpec对象或格式规范文件路径
        """
        if format_spec is None:
            # 加载默认格式规范
            default_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "config", "formats", "fujian_tech_college.json"
            )
            format_spec = self.load_format_spec(default_path)
        
        if isinstance(format_spec, str):
            format_spec = self.load_format_spec(format_spec)
        
        self.format_spec = format_spec
    
    @staticmethod
    def load_format_spec(filepath):
        """
        从JSON文件加载格式规范
        
        参数：
            filepath: str，JSON文件路径
        
        返回：
            FormatSpec对象
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"格式规范文件不存在: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            format_data = json.load(f)
        
        return FormatSpec(format_data)
    
    def apply_page_setup(self, doc):
        """
        应用页面设置
        
        参数：
            doc: Word.Document对象
        """
        section = doc.Sections(1)
        ps = section.PageSetup
        
        # 设置纸张大小（A4）
        ps.PaperSize = 9  # wdPaperA4
        
        # 设置页边距
        ps.TopMargin = self.format_spec.get_margin_pt("上边距", 2.54)
        ps.BottomMargin = self.format_spec.get_margin_pt("下边距", 2.54)
        ps.LeftMargin = self.format_spec.get_margin_pt("左边距", 3.17)
        ps.RightMargin = self.format_spec.get_margin_pt("右边距", 3.17)
        
        # 设置页眉页脚边距
        ps.HeaderDistance = self.format_spec.get_margin_pt("页眉", 1.5)
        ps.FooterDistance = self.format_spec.get_margin_pt("页脚", 1.75)
    
    def apply_font(self, rng, element_type, language="zh", bold=False):
        """
        应用字体格式
        
        参数：
            rng: Word.Range对象
            element_type: str，元素类型（title, heading1, heading2, heading3, body, caption, reference）
            language: str，语言（zh, en）
            bold: bool，是否加粗
        """
        # 获取字体大小
        size_map = {
            "title": "论文题目",
            "heading1": "一级标题",
            "heading2": "二级标题",
            "heading3": "三级标题",
            "body": "正文",
            "abstract_title": "摘要标题",
            "abstract_body": "摘要正文",
            "keywords": "关键词",
            "reference_title": "参考文献标题",
            "reference_item": "参考文献条目",
            "caption": "图表标题",
            "header_footer": "页眉页脚"
        }
        
        size_key = size_map.get(element_type, "正文")
        font_size = self.format_spec.get_font_size(size_key, 12)
        
        # 获取字体名称
        font_type_map = {
            "title": "title",
            "heading1": "heading",
            "heading2": "heading",
            "heading3": "heading",
            "body": "body",
            "abstract_title": "heading",
            "abstract_body": "body",
            "keywords": "body",
            "reference_title": "heading",
            "reference_item": "reference",
            "caption": "caption",
            "header_footer": "body"
        }
        
        font_type = font_type_map.get(element_type, "body")
        zh_font = self.format_spec.get_font_name(font_type, "zh")
        en_font = self.format_spec.get_font_name(font_type, "en")
        
        # 应用字体
        rng.Font.NameFarEast = zh_font      # 中文字符字体
        rng.Font.NameAscii = en_font        # ASCII/英文字体
        rng.Font.NameOther = en_font        # 其他字符字体
        rng.Font.Size = font_size
        rng.Font.Bold = bold
    
    def apply_paragraph_format(self, para, element_type="body"):
        """
        应用段落格式
        
        参数：
            para: Word.Paragraph对象
            element_type: str，元素类型
        """
        pf = para.Format
        
        # 行距
        line_spacing = self.format_spec.get_line_spacing()
        pf.LineSpacingRule = 5  # wdLineSpaceMultiple
        pf.LineSpacing = line_spacing * 12  # 基于12pt基准
        
        # 首行缩进
        if element_type in ["body", "abstract_body", "reference_item"]:
            indent_chars = self.format_spec.get_first_line_indent()
            pf.FirstLineIndent = indent_chars * 12  # 每个字符约12pt
        
        # 段前段后间距
        if "heading" in element_type:
            pf.SpaceBefore = 12  # 标题段前12pt
            pf.SpaceAfter = 6    # 标题段后6pt
        else:
            pf.SpaceBefore = 0
            pf.SpaceAfter = 0
        
        # 对齐方式
        align_map = {
            "left": 0,
            "center": 1,
            "right": 2,
            "justify": 3
        }
        
        if "heading" in element_type:
            alignment = self.format_spec.get_alignment("heading")
        else:
            alignment = self.format_spec.get_alignment("body")
        
        pf.Alignment = align_map.get(alignment, 3)
    
    def apply_heading_style(self, doc, heading_level, style_name=None):
        """
        应用标题样式
        
        参数：
            doc: Word.Document对象
            heading_level: int，标题级别（1, 2, 3）
            style_name: str，样式名称（默认使用Word内置样式）
        """
        if style_name is None:
            style_names = {
                1: "标题 1",
                2: "标题 2",
                3: "标题 3"
            }
            style_name = style_names.get(heading_level, "正文")
        
        # 尝试设置样式
        try:
            style = doc.Styles(style_name)
            return style
        except:
            # 样式不存在，使用默认
            try:
                style = doc.Styles(style_name.replace(" ", ""))
                return style
            except:
                return None
    
    def set_style(self, selection, style_name):
        """
        安全地设置当前Selection的段落样式
        
        参数：
            selection: Word.Selection对象
            style_name: str，样式名称
        """
        for name in [style_name, style_name.replace(" ", "")]:
            try:
                selection.Style = selection.Document.Styles(name)
                return True
            except:
                pass
        return False
    
    def set_para_style(self, para, style_name):
        """
        安全地设置指定段落的样式
        
        参数：
            para: Word.Paragraph对象
            style_name: str，样式名称
        """
        for name in [style_name, style_name.replace(" ", "")]:
            try:
                para.Style = para.Document.Styles(name)
                return True
            except:
                pass
        return False
    
    def apply_format_to_document(self, doc):
        """
        对整个文档应用格式规范
        
        参数：
            doc: Word.Document对象
        
        返回：
            bool，是否成功
        """
        try:
            # 应用页面设置
            self.apply_page_setup(doc)
            
            # 遍历所有段落，应用格式
            for para in doc.Paragraphs:
                style_name = para.Style.NameLocal
                rng = para.Range
                
                # 根据样式类型应用格式
                if "标题 1" in style_name or "Heading 1" in style_name:
                    self.apply_font(rng, "heading1", bold=True)
                    self.apply_paragraph_format(para, "heading1")
                
                elif "标题 2" in style_name or "Heading 2" in style_name:
                    self.apply_font(rng, "heading2", bold=True)
                    self.apply_paragraph_format(para, "heading2")
                
                elif "标题 3" in style_name or "Heading 3" in style_name:
                    self.apply_font(rng, "heading3", bold=True)
                    self.apply_paragraph_format(para, "heading3")
                
                else:
                    # 正文段落
                    self.apply_font(rng, "body")
                    self.apply_paragraph_format(para, "body")
            
            return True
            
        except Exception as e:
            print(f"格式应用失败: {e}")
            return False

# ============================================================
# 快捷函数
# ============================================================

def load_default_format():
    """加载默认格式规范（福建技术师范学院）"""
    default_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "config", "formats", "fujian_tech_college.json"
    )
    return FormatManager.load_format_spec(default_path)

def create_format_manager(format_path=None):
    """
    创建格式管理器
    
    参数：
        format_path: str，格式规范文件路径
    
    返回：
        FormatManager对象
    """
    return FormatManager(format_path)

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试格式管理器模块...")
    
    try:
        # 测试格式规范加载
        spec = load_default_format()
        print(f"[OK] 格式规范加载成功: {spec.data.get('学校名称', '未知')}")
        
        print(f"  上边距: {spec.get_margin_pt('上边距'):.2f}pt")
        print(f"  论文题目字号: {spec.get_font_size('论文题目')}pt")
        print(f"  中文标题字体: {spec.get_font_name('title', 'zh')}")
        print(f"  行距: {spec.get_line_spacing()}倍")
        
        # 测试格式管理器
        manager = FormatManager(spec)
        print("[OK] 格式管理器创建成功")
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()