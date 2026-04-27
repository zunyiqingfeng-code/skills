#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模板引擎模块
================
功能：解析论文模板，支持占位符替换和结构化内容填充
特性：
  [PASS] 加载Word模板文件
  [PASS] 支持{{placeholder}}占位符替换
  [PASS] 结构化内容填充（章节、段落、列表）
  [PASS] 模板变量提取和验证
  [PASS] 批量替换和内容合并
"""

import os
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

# ============================================================
# 模板解析器
# ============================================================

class TemplateParser:
    """模板解析器，提取模板中的占位符和结构信息"""
    
    def __init__(self, template_path=None):
        """
        初始化模板解析器
        
        参数：
            template_path: str，模板文件路径
        """
        self.template_path = template_path
        self.document = None
        self.placeholders = []
        self.structure = []
        
        if template_path and os.path.exists(template_path):
            self.load_template(template_path)
    
    def load_template(self, template_path):
        """
        加载模板文件
        
        参数：
            template_path: str，模板文件路径
        """
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"模板文件不存在: {template_path}")
        
        self.template_path = template_path
        self.document = Document(template_path)
        self._parse_template()
    
    def _parse_template(self):
        """解析模板，提取占位符和结构"""
        self.placeholders = []
        self.structure = []
        
        if self.document is None:
            return
        
        # 正则表达式匹配占位符：{{placeholder}}
        placeholder_pattern = r'\{\{([^}]+)\}\}'
        
        # 遍历所有段落
        for para_idx, paragraph in enumerate(self.document.paragraphs):
            text = paragraph.text
            matches = re.findall(placeholder_pattern, text)
            
            for match in matches:
                placeholder = match.strip()
                self.placeholders.append({
                    'name': placeholder,
                    'paragraph_idx': para_idx,
                    'text': text,
                    'full_match': f'{{{{{placeholder}}}}}'
                })
        
        # 提取文档结构（标题级别）
        for para_idx, paragraph in enumerate(self.document.paragraphs):
            style_name = paragraph.style.name
            text = paragraph.text
            
            # 判断是否为标题
            is_heading = False
            heading_level = 0
            
            if style_name.startswith('Heading'):
                try:
                    heading_level = int(style_name.replace('Heading', '').strip())
                    is_heading = True
                except:
                    pass
            
            self.structure.append({
                'idx': para_idx,
                'text': text,
                'style': style_name,
                'is_heading': is_heading,
                'heading_level': heading_level
            })
    
    def get_placeholders(self):
        """获取所有占位符列表"""
        return [p['name'] for p in self.placeholders]
    
    def get_structure(self):
        """获取文档结构"""
        return self.structure
    
    def validate_data(self, data):
        """
        验证数据是否包含所有必需占位符
        
        参数：
            data: dict，填充数据
        
        返回：
            tuple: (bool, list) 是否有效，缺失的占位符列表
        """
        required = set(self.get_placeholders())
        provided = set(data.keys())
        missing = required - provided
        
        return len(missing) == 0, list(missing)
    
    def generate_content_map(self, data):
        """
        根据模板结构生成内容映射
        
        参数：
            data: dict，填充数据
        
        返回：
            dict，内容映射
        """
        content_map = {}
        
        for item in self.structure:
            para_idx = item['idx']
            text = item['text']
            
            # 替换占位符
            replaced_text = text
            for placeholder in self.placeholders:
                if placeholder['paragraph_idx'] == para_idx:
                    placeholder_name = placeholder['name']
                    if placeholder_name in data:
                        replaced_text = replaced_text.replace(
                            placeholder['full_match'],
                            str(data[placeholder_name])
                        )
            
            content_map[para_idx] = {
                'original_text': text,
                'replaced_text': replaced_text,
                'style': item['style'],
                'is_heading': item['is_heading'],
                'heading_level': item['heading_level']
            }
        
        return content_map

# ============================================================
# 模板引擎
# ============================================================

class TemplateEngine:
    """模板引擎，执行模板填充和文档生成"""
    
    def __init__(self, template_path=None):
        """
        初始化模板引擎
        
        参数：
            template_path: str，模板文件路径
        """
        self.parser = TemplateParser(template_path)
        self.template_path = template_path
    
    def load_template(self, template_path):
        """
        加载模板文件
        
        参数：
            template_path: str，模板文件路径
        """
        self.template_path = template_path
        self.parser.load_template(template_path)
    
    def fill_template(self, data, output_path=None):
        """
        填充模板并生成新文档
        
        参数：
            data: dict，填充数据
            output_path: str，输出文件路径
        
        返回：
            str，输出文件路径
        """
        if self.template_path is None:
            raise ValueError("未加载模板文件")
        
        # 验证数据
        is_valid, missing = self.parser.validate_data(data)
        if not is_valid:
            print(f"警告: 缺少以下占位符: {missing}")
        
        # 创建新文档
        if self.parser.document is None:
            doc = Document()
        else:
            # 复制模板文档
            doc = Document(self.template_path)
        
        # 生成内容映射
        content_map = self.parser.generate_content_map(data)
        
        # 如果是新文档，按结构生成内容
        if self.parser.document is None:
            self._create_document_from_map(doc, content_map)
        else:
            # 修改现有文档
            self._update_document_from_map(doc, content_map)
        
        # 保存文档
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(self.template_path))[0]
            output_path = f"{base_name}_filled.docx"
        
        doc.save(output_path)
        return output_path
    
    def _create_document_from_map(self, doc, content_map):
        """
        根据内容映射创建新文档
        
        参数：
            doc: Document对象
            content_map: dict，内容映射
        """
        # 按段落索引排序
        sorted_items = sorted(content_map.items(), key=lambda x: x[0])
        
        for para_idx, content in sorted_items:
            paragraph = doc.add_paragraph(content['replaced_text'])
            
            # 应用样式
            if content['style']:
                try:
                    paragraph.style = doc.styles[content['style']]
                except:
                    pass
            
            # 如果是标题，设置大纲级别
            if content['is_heading'] and content['heading_level'] > 0:
                try:
                    paragraph.style = doc.styles[f'Heading {content["heading_level"]}']
                except:
                    pass
    
    def _update_document_from_map(self, doc, content_map):
        """
        更新现有文档内容
        
        参数：
            doc: Document对象
            content_map: dict，内容映射
        """
        # 更新段落文本
        for para_idx, paragraph in enumerate(doc.paragraphs):
            if para_idx in content_map:
                content = content_map[para_idx]
                if content['replaced_text'] != content['original_text']:
                    # 清除原有文本
                    for run in paragraph.runs:
                        run.text = ""
                    # 添加新文本
                    paragraph.add_run(content['replaced_text'])
    
    def fill_structured_content(self, structured_data, output_path=None):
        """
        填充结构化内容（章节、段落等）
        
        参数：
            structured_data: dict，结构化数据
            output_path: str，输出文件路径
        
        返回：
            str，输出文件路径
        """
        # 创建新文档
        doc = Document()
        
        # 添加封面
        if 'cover' in structured_data:
            self._add_cover(doc, structured_data['cover'])
        
        # 添加摘要
        if 'abstract_zh' in structured_data:
            self._add_abstract(doc, structured_data['abstract_zh'], is_chinese=True)
        
        if 'abstract_en' in structured_data:
            self._add_abstract(doc, structured_data['abstract_en'], is_chinese=False)
        
        # 添加目录占位
        self._add_toc_placeholder(doc)
        
        # 添加章节
        if 'chapters' in structured_data:
            for chapter in structured_data['chapters']:
                self._add_chapter(doc, chapter)
        
        # 添加参考文献
        if 'references' in structured_data:
            self._add_references(doc, structured_data['references'])
        
        # 保存文档
        if output_path is None:
            output_path = "generated_thesis.docx"
        
        doc.save(output_path)
        return output_path
    
    def _add_cover(self, doc, cover_data):
        """添加封面"""
        # 学校名称
        if 'school' in cover_data:
            p = doc.add_paragraph(cover_data['school'])
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self._apply_font(p, '黑体', 22, bold=True)
        
        doc.add_paragraph()
        
        # 论文标题
        if 'title' in cover_data:
            p = doc.add_paragraph(f"题目：{cover_data['title']}")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self._apply_font(p, '黑体', 18, bold=True)
        
        doc.add_paragraph()
        
        # 作者信息
        info_items = [
            ('作    者', cover_data.get('author', '')),
            ('专    业', cover_data.get('major', '')),
            ('指导教师', cover_data.get('advisor', '')),
            ('完成时间', cover_data.get('year', '2026') + '年'),
        ]
        
        for label, value in info_items:
            if value:
                p = doc.add_paragraph(f"{label}：{value}")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                self._apply_font(p, '宋体', 14)
        
        # 分页
        doc.add_page_break()
    
    def _add_abstract(self, doc, abstract_data, is_chinese=True):
        """添加摘要"""
        title = "摘  要" if is_chinese else "Abstract"
        p = doc.add_paragraph(title)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._apply_font(p, '黑体' if is_chinese else 'Times New Roman', 14, bold=True)
        
        doc.add_paragraph()
        
        # 摘要正文
        if 'content' in abstract_data:
            p = doc.add_paragraph(abstract_data['content'])
            self._apply_font(p, '宋体' if is_chinese else 'Times New Roman', 12)
            p.paragraph_format.first_line_indent = Cm(0.74)  # 2字符缩进
        
        doc.add_paragraph()
        
        # 关键词
        if 'keywords' in abstract_data:
            kw_label = "关键词：" if is_chinese else "Keywords: "
            kw_text = kw_label + ("；" if is_chinese else "; ").join(abstract_data['keywords'])
            p = doc.add_paragraph(kw_text)
            self._apply_font(p, '宋体' if is_chinese else 'Times New Roman', 12)
        
        doc.add_page_break()
    
    def _add_toc_placeholder(self, doc):
        """添加目录占位符"""
        p = doc.add_paragraph("目  录")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._apply_font(p, '黑体', 14, bold=True)
        
        doc.add_paragraph()
        doc.add_paragraph("[目录将在此自动生成]")
        
        doc.add_page_break()
    
    def _add_chapter(self, doc, chapter_data):
        """添加章节"""
        # 章标题
        if 'title' in chapter_data:
            p = doc.add_paragraph(chapter_data['title'])
            p.style = doc.styles['Heading 1']
            self._apply_font(p, '黑体', 16, bold=True)
        
        # 节内容
        if 'sections' in chapter_data:
            for section in chapter_data['sections']:
                if 'title' in section:
                    p = doc.add_paragraph(section['title'])
                    p.style = doc.styles['Heading 2']
                    self._apply_font(p, '黑体', 15, bold=True)
                
                if 'content' in section:
                    p = doc.add_paragraph(section['content'])
                    self._apply_font(p, '宋体', 12)
                    p.paragraph_format.first_line_indent = Cm(0.74)
    
    def _add_references(self, doc, references):
        """添加参考文献"""
        p = doc.add_paragraph("参考文献")
        p.style = doc.styles['Heading 1']
        self._apply_font(p, '黑体', 16, bold=True)
        
        for ref in references:
            p = doc.add_paragraph(ref)
            self._apply_font(p, '宋体', 10.5)
    
    def _apply_font(self, paragraph, font_name, size_pt, bold=False):
        """应用字体格式"""
        for run in paragraph.runs:
            run.font.name = font_name
            run.font.size = Pt(size_pt)
            run.font.bold = bold
            
            # 设置中文字体
            if font_name in ['宋体', '黑体', '楷体', '仿宋']:
                r = run._element.rPr.rFonts
                r.set(qn('w:eastAsia'), font_name)

# ============================================================
# 快捷函数
# ============================================================

def load_template(template_path):
    """
    加载模板文件
    
    参数：
        template_path: str，模板文件路径
    
    返回：
        TemplateEngine对象
    """
    return TemplateEngine(template_path)

def fill_template_simple(template_path, data, output_path=None):
    """
    简单模板填充
    
    参数：
        template_path: str，模板文件路径
        data: dict，填充数据
        output_path: str，输出文件路径
    
    返回：
        str，输出文件路径
    """
    engine = TemplateEngine(template_path)
    return engine.fill_template(data, output_path)

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试模板引擎模块...")
    
    try:
        # 测试数据
        test_data = {
            "title": "基于深度学习的图像分类研究",
            "author": "张三",
            "school": "某某大学",
            "year": "2026",
            "abstract_zh": "本文研究了基于深度学习的图像分类方法...",
            "keywords_zh": ["深度学习", "图像分类", "卷积神经网络"],
            "abstract_en": "This paper studies deep learning based image classification...",
            "keywords_en": ["deep learning", "image classification", "CNN"]
        }
        
        # 测试结构化内容生成
        structured_data = {
            "cover": {
                "school": "某某大学",
                "title": "基于深度学习的图像分类研究",
                "author": "张三",
                "major": "计算机科学与技术",
                "advisor": "李四教授",
                "year": "2026"
            },
            "abstract_zh": {
                "content": "本文研究了基于深度学习的图像分类方法...",
                "keywords": ["深度学习", "图像分类", "卷积神经网络"]
            },
            "abstract_en": {
                "content": "This paper studies deep learning based image classification...",
                "keywords": ["deep learning", "image classification", "CNN"]
            },
            "chapters": [
                {
                    "title": "第一章 绪论",
                    "sections": [
                        {
                            "title": "1.1 研究背景",
                            "content": "随着人工智能技术的发展..."
                        }
                    ]
                }
            ],
            "references": [
                "[1] 作者. 文章标题[J]. 期刊名, 年份, 卷(期): 起始页-结束页."
            ]
        }
        
        # 创建模板引擎
        engine = TemplateEngine()
        
        # 测试结构化内容生成
        output_path = engine.fill_structured_content(structured_data, "test_template_output.docx")
        print(f"[OK] 模板生成成功: {output_path}")
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()