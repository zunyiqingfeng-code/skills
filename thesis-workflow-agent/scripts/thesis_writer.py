#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
学术论文自动生成技能 - ThesisWriter
=====================================
功能：用 Python win32com 控制 Word，自动生成格式规范的中文学术论文
特性：
  [PASS] 封面、中英文摘要、目录、章节、参考文献完整结构
  [PASS] 可点击目录（Ctrl+点击跳转，Word原生TOC字段+\h参数）
  [PASS] 字体/字号/行距/缩进全套规范自动应用
  [PASS] 正确工作流：先写内容+应用标题样式，最后插入TOC

使用示例：
    from skill_thesis_writer import ThesisWriter, create_thesis_from_dict

    content = {
        "title": "圆锥直齿轮参数化建模系统的设计与实现",
        "author": "曾金昌",
        "major": "机械工程",
        "advisor": "xxx教授",
        "school": "xxx大学",
        "year": "2026",
        "abstract_zh": "本文研究了...",
        "keywords_zh": ["圆锥齿轮", "参数化建模", "SolidWorks"],
        "abstract_en": "This paper studies...",
        "keywords_en": ["bevel gear", "parametric modeling", "SolidWorks"],
        "chapters": [
            {
                "title": "第一章 绪论",
                "sections": [
                    {
                        "title": "1.1 研究背景",
                        "content": "随着机械制造业的发展...",
                        "subsections": [
                            {"title": "1.1.1 国内研究现状", "content": "国内学者..."},
                            {"title": "1.1.2 国外研究现状", "content": "国外学者..."},
                        ]
                    },
                    {"title": "1.2 研究目的与意义", "content": "本研究旨在..."},
                    {"title": "1.3 本文结构", "content": "全文共分x章..."},
                ]
            },
        ],
        "references": [
            "[1] 作者. 文章标题[J]. 期刊名, 年份, 卷(期): 起始页-结束页.",
            "[2] Author. Title[M]. Publisher, Year.",
        ]
    }

    result = create_thesis_from_dict(content, "我的论文.docx")
    if result["success"]:
        print(f"[PASS] 论文已生成: {result['path']}")

作者: DS (基于曾金昌的格式规范)
创建: 2026-03-29
"""

import win32com.client
import os
import sys
import traceback

DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")

# ============================================================
#  字体与格式规范表（中国高校通用标准）
# ============================================================
#  字号对照：小二=18pt  三号=16pt  小三=15pt  四号=14pt
#            小四=12pt  五号=10.5pt  小五=9pt
#
#  元素         中文字体  英文字体             字号    加粗  对齐
#  ----------------------------------------------------------------
#  封面标题      黑体      Times New Roman      18pt   是    居中
#  一级标题      黑体      Times New Roman      16pt   是    左对齐（居中亦可）
#  二级标题      黑体      Times New Roman      15pt   是    左对齐
#  三级标题      黑体      Times New Roman      12pt   是    左对齐
#  正文          宋体      Times New Roman      12pt   否    两端对齐
#  摘要标题      黑体      Times New Roman      14pt   是    居中
#  参考文献条目  宋体      Times New Roman      10.5pt 否    左对齐
#  页眉页脚      宋体      Times New Roman      10.5pt 否    居中
#
#  行距：正文1.5倍  标题段前6pt/段后6pt
#  首行缩进：正文2字符（24pt）
#  页边距：上下2.54cm  左3.17cm  右3.17cm（A4标准论文）
# ============================================================

def cm_to_pt(cm):
    """厘米 → 磅 (1cm = 28.35pt)"""
    return cm * 28.35

def pt_to_twips(pt):
    """磅 → Twips (1pt = 20 twips)，win32com部分属性用Twips"""
    return pt * 20


class ThesisWriter:
    """学术论文写作器（win32com驱动Word）"""

    def __init__(self, visible=False):
        """启动Word（visible=True可显示窗口调试）"""
        self.word = win32com.client.Dispatch("Word.Application")
        self.word.Visible = visible
        self.doc = None
        self.sel = None

    def quit(self):
        """关闭Word"""
        try:
            self.word.Quit()
        except:
            pass

    # =========================================================
    # 页面设置
    # =========================================================
    def setup_page(self):
        """A4 + 标准论文边距（上下2.54cm，左3.17cm，右3.17cm）"""
        section = self.doc.Sections(1)
        ps = section.PageSetup
        ps.PaperSize = 9                    # wdPaperA4
        ps.TopMargin = cm_to_pt(2.54)
        ps.BottomMargin = cm_to_pt(2.54)
        ps.LeftMargin = cm_to_pt(3.17)
        ps.RightMargin = cm_to_pt(3.17)

    # =========================================================
    # 字体应用
    # =========================================================
    def apply_font(self, rng, zh_name, en_name, size_pt, bold=False):
        """给Range应用双语字体规范"""
        rng.Font.NameFarEast = zh_name     # 中文字符字体
        rng.Font.NameAscii   = en_name     # ASCII/英文字体
        rng.Font.NameOther   = en_name     # 其他字符字体
        rng.Font.Size = size_pt
        rng.Font.Bold = bold

    def apply_para_format(self, para, line_spacing_mult=1.5,
                           first_indent_pt=0, space_before=0, space_after=6,
                           align="justify"):
        """
        段落格式设置
        line_spacing_mult: 行距倍数（1.5=1.5倍行距）
        first_indent_pt: 首行缩进磅数（正文用24pt=2字符）
        space_before/after: 段前/段后磅数
        align: left/center/right/justify
        """
        pf = para.Format
        pf.LineSpacingRule = 5                          # wdLineSpaceMultiple
        pf.LineSpacing = line_spacing_mult * 12         # 基于12pt基准
        if first_indent_pt > 0:
            pf.FirstLineIndent = first_indent_pt
        pf.SpaceBefore = space_before
        pf.SpaceAfter  = space_after
        align_map = {"left": 0, "center": 1, "right": 2, "justify": 3}
        pf.Alignment = align_map.get(align, 3)

    # =========================================================
    # 样式应用（标题1/2/3/正文）
    # =========================================================
    def set_style(self, style_name):
        """安全地设置当前Selection的段落样式"""
        for name in [style_name, style_name.replace(" ", "")]:
            try:
                self.sel.Style = self.doc.Styles(name)
                return True
            except:
                pass
        return False

    def set_para_style(self, para, style_name):
        """安全地设置指定段落的样式"""
        for name in [style_name, style_name.replace(" ", "")]:
            try:
                para.Style = self.doc.Styles(name)
                return True
            except:
                pass
        return False

    # =========================================================
    # 正确的写作工作流
    # =========================================================
    def write_thesis(self, content, output_path):
        """
        主函数：按正确顺序生成完整论文

        工作流（铁律：先全部内容+样式，最后插入目录）：
        1. 写封面（无标题样式）
        2. 写中文摘要（无标题样式）
        3. 写英文摘要（无标题样式）
        4. 在目录位置放 Bookmark 占位符
        5. 写所有章节（应用标题1/2/3样式）← 这一步是TOC生成的基础
        6. 写参考文献（标题1样式）
        7. 回到Bookmark位置，插入TOC字段（\h参数=Ctrl+点击跳转）
        8. 更新目录
        9. 保存
        """
        self.doc = self.word.Documents.Add()
        self.sel = self.word.Selection
        self.setup_page()

        # --- 1. 封面 ---
        self._write_cover(content)

        # --- 2. 中文摘要 ---
        self._write_abstract_zh(content)

        # --- 3. 英文摘要 ---
        self._write_abstract_en(content)

        # --- 4. 目录占位（记录位置，先插空白页）---
        toc_insert_pos = self._prepare_toc_placeholder()

        # --- 5. 各章节（标题1/2/3样式）---
        self._write_chapters(content)

        # --- 6. 参考文献（标题1样式）---
        self._write_references(content)

        # --- 7. 回填TOC字段（Ctrl+点击关键：\h参数）---
        self._insert_toc_field(toc_insert_pos)

        # --- 8. 保存 ---
        self.doc.SaveAs(output_path)
        return output_path

    # =========================================================
    # 各部分写作函数
    # =========================================================
    def _write_cover(self, content):
        """封面：学校、论文标题、作者、指导教师、年份"""
        sel = self.sel
        doc = self.doc

        sel.TypeParagraph()
        sel.TypeParagraph()

        # 学校名称
        school = content.get("school", "")
        if school:
            sel.TypeText(school + "\n")
            para = doc.Paragraphs(doc.Paragraphs.Count - 1)
            self.apply_font(para.Range, "黑体", "Times New Roman", 22, bold=True)
            para.Format.Alignment = 1  # 居中

        sel.TypeParagraph()
        sel.TypeText("本科毕业论文（设计）\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 1)
        self.apply_font(para.Range, "宋体", "Times New Roman", 16)
        para.Format.Alignment = 1

        sel.TypeParagraph()
        sel.TypeParagraph()

        # 论文标题（黑体，小二=18pt，居中）
        title = content.get("title", "论文标题")
        sel.TypeText(f"题目：{title}\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 1)
        self.apply_font(para.Range, "黑体", "Times New Roman", 18, bold=True)
        para.Format.Alignment = 1

        sel.TypeParagraph()
        sel.TypeParagraph()

        # 作者信息
        info_items = [
            ("作    者", content.get("author", "")),
            ("专    业", content.get("major", "")),
            ("指导教师", content.get("advisor", "")),
            ("完成时间", content.get("year", "2026") + "年"),
        ]
        for label, value in info_items:
            if value:
                sel.TypeText(f"{label}：{value}\n")
                para = doc.Paragraphs(doc.Paragraphs.Count - 1)
                self.apply_font(para.Range, "宋体", "Times New Roman", 14)
                para.Format.Alignment = 1

        sel.InsertBreak(7)  # 分页

    def _write_abstract_zh(self, content):
        """中文摘要页"""
        sel = self.sel
        doc = self.doc

        # 标题"摘要"（黑体，四号=14pt，居中）
        sel.TypeText("摘  要\n\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 2)
        self.apply_font(para.Range, "黑体", "Times New Roman", 14, bold=True)
        para.Format.Alignment = 1

        # 摘要正文（宋体，小四=12pt，首行缩进2字符，1.5倍行距）
        abstract = content.get("abstract_zh", "")
        sel.TypeText(abstract + "\n\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 2)
        self.apply_font(para.Range, "宋体", "Times New Roman", 12)
        self.apply_para_format(para, line_spacing_mult=1.5, first_indent_pt=24)

        # 关键词
        kws = "；".join(content.get("keywords_zh", []))
        sel.TypeText(f"关键词：{kws}\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 1)
        self.apply_font(para.Range, "宋体", "Times New Roman", 12, bold=False)

        sel.InsertBreak(7)

    def _write_abstract_en(self, content):
        """英文摘要页"""
        sel = self.sel
        doc = self.doc

        # Abstract标题
        sel.TypeText("Abstract\n\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 2)
        self.apply_font(para.Range, "Times New Roman", "Times New Roman", 14, bold=True)
        para.Format.Alignment = 1

        # 正文
        abstract_en = content.get("abstract_en", "")
        sel.TypeText(abstract_en + "\n\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 2)
        self.apply_font(para.Range, "Times New Roman", "Times New Roman", 12)
        self.apply_para_format(para, line_spacing_mult=1.5, first_indent_pt=24)

        # Keywords
        kws = "; ".join(content.get("keywords_en", []))
        sel.TypeText(f"Keywords: {kws}\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 1)
        self.apply_font(para.Range, "Times New Roman", "Times New Roman", 12)

        sel.InsertBreak(7)

    def _prepare_toc_placeholder(self):
        """
        在目录页放置占位符，记录TOC插入位置

        返回：toc_insert_pos（字符位置，稍后在此插入TOC字段）
        """
        sel = self.sel
        doc = self.doc

        # 写"目录"标题
        sel.TypeText("目  录\n\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 2)
        self.apply_font(para.Range, "黑体", "Times New Roman", 14, bold=True)
        para.Format.Alignment = 1

        # 记录当前光标位置（TOC字段将在此处插入）
        toc_insert_pos = sel.Range.Start

        # 预留几个空行（TOC展开后会填充）
        sel.TypeParagraph()
        sel.TypeParagraph()

        sel.InsertBreak(7)  # 分页，目录结束

        return toc_insert_pos

    def _write_chapters(self, content):
        """
        写全部章节，正确应用标题样式（这是TOC自动生成的基础）

        关键原则：
        - 一级标题（第X章）→ 样式"标题 1" (Heading 1)
        - 二级标题（X.X）  → 样式"标题 2" (Heading 2)
        - 三级标题（X.X.X）→ 样式"标题 3" (Heading 3)
        - 正文              → 样式"正文" (Normal)
        - 正确做法：先设置样式，再TypeText
        """
        sel = self.sel
        doc = self.doc
        chapters = content.get("chapters", [])

        for chapter in chapters:
            # ---- 一级标题（标题1）----
            self.set_style("标题 1")
            sel.TypeText(chapter["title"] + "\n")

            # 自定义一级标题格式（黑体16pt，段前12pt段后6pt）
            para = doc.Paragraphs(doc.Paragraphs.Count - 1)
            self.apply_font(para.Range, "黑体", "Times New Roman", 16, bold=True)
            para.Format.SpaceBefore = 12
            para.Format.SpaceAfter = 6

            # 恢复正文样式
            self.set_style("正文")

            for section in chapter.get("sections", []):
                # ---- 二级标题（标题2）----
                self.set_style("标题 2")
                sel.TypeText(section["title"] + "\n")

                para = doc.Paragraphs(doc.Paragraphs.Count - 1)
                self.apply_font(para.Range, "黑体", "Times New Roman", 15, bold=True)
                para.Format.SpaceBefore = 6
                para.Format.SpaceAfter = 6

                self.set_style("正文")

                # 节正文
                if section.get("content"):
                    for text_para in section["content"].split("\n"):
                        if text_para.strip():
                            sel.TypeText(text_para + "\n")
                            para = doc.Paragraphs(doc.Paragraphs.Count - 1)
                            self.apply_font(para.Range, "宋体", "Times New Roman", 12)
                            self.apply_para_format(para, first_indent_pt=24)

                for subsection in section.get("subsections", []):
                    # ---- 三级标题（标题3）----
                    self.set_style("标题 3")
                    sel.TypeText(subsection["title"] + "\n")

                    para = doc.Paragraphs(doc.Paragraphs.Count - 1)
                    self.apply_font(para.Range, "黑体", "Times New Roman", 12, bold=True)
                    para.Format.SpaceBefore = 6
                    para.Format.SpaceAfter = 0

                    self.set_style("正文")

                    # 小节正文
                    if subsection.get("content"):
                        for text_para in subsection["content"].split("\n"):
                            if text_para.strip():
                                sel.TypeText(text_para + "\n")
                                para = doc.Paragraphs(doc.Paragraphs.Count - 1)
                                self.apply_font(para.Range, "宋体", "Times New Roman", 12)
                                self.apply_para_format(para, first_indent_pt=24)

    def _write_references(self, content):
        """写参考文献（一级标题+条目列表）"""
        sel = self.sel
        doc = self.doc

        # 参考文献标题（标题1样式，会出现在目录中）
        self.set_style("标题 1")
        sel.TypeText("参考文献\n")
        para = doc.Paragraphs(doc.Paragraphs.Count - 1)
        self.apply_font(para.Range, "黑体", "Times New Roman", 16, bold=True)
        para.Format.SpaceBefore = 12
        para.Format.SpaceAfter = 6

        self.set_style("正文")

        for ref in content.get("references", []):
            sel.TypeText(ref + "\n")
            para = doc.Paragraphs(doc.Paragraphs.Count - 1)
            self.apply_font(para.Range, "宋体", "Times New Roman", 10.5)
            self.apply_para_format(para, line_spacing_mult=1.25,
                                   first_indent_pt=0, space_before=0, space_after=0,
                                   align="left")

    def _insert_toc_field(self, toc_insert_pos):
        """
        在记录的位置插入Word原生TOC字段

        TOC字段参数说明：
          \\o "1-3"  → 包含标题1到标题3级
          \\h        → ★ 关键！创建超链接，启用 Ctrl+点击跳转
          \\z        → 在Web视图中隐藏制表符前导符
          \\u        → 使用段落大纲级别（不依赖标题样式名）

        注意：\h 参数是 Ctrl+点击目录跳转的核心！缺少它目录将是静态文本。
        """
        try:
            rng = self.doc.Range(toc_insert_pos, toc_insert_pos)

            # 添加TOC字段（Type=37 = wdFieldTOC）
            field = self.doc.Fields.Add(Range=rng, Type=37)
            field.Code.Text = 'TOC \\o "1-3" \\h \\z \\u'

            # 更新目录（扫描文档中的标题样式，生成目录条目）
            field.Update()

            return True
        except Exception as e:
            print(f"[WARN] TOC插入失败: {e}")
            return False


# ============================================================
# 便捷调用函数
# ============================================================

def create_thesis_from_dict(content, filename="论文.docx", output_dir=DESKTOP):
    """
    一行代码生成完整论文

    参数：
        content: 论文内容字典（见ThesisWriter.write_thesis的文档）
        filename: 输出文件名
        output_dir: 输出目录（默认桌面）

    返回：
        {"success": True/False, "path": "...", "error": "..."}
    """
    output_path = os.path.join(output_dir, filename)
    writer = ThesisWriter(visible=False)

    try:
        path = writer.write_thesis(content, output_path)
        writer.doc.Close()
        return {"success": True, "path": path}
    except Exception as e:
        return {"success": False, "error": str(e), "trace": traceback.format_exc()}
    finally:
        writer.quit()


def format_existing_doc(doc_path, output_path=None):
    """
    格式修复：对已有Word文档应用标准论文格式
    - 修复所有段落的字体（宋体/TNR）
    - 修复行距（正文1.5倍）
    - 修复首行缩进（2字符=24pt）
    - 修复标题字体
    """
    if output_path is None:
        base, ext = os.path.splitext(doc_path)
        output_path = base + "_格式修复版" + ext

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False

    try:
        doc = word.Documents.Open(doc_path)

        for para in doc.Paragraphs:
            style_name = para.Style.NameLocal
            rng = para.Range

            if "标题 1" in style_name or "Heading 1" in style_name:
                rng.Font.NameFarEast = "黑体"
                rng.Font.NameAscii = "Times New Roman"
                rng.Font.Size = 16
                rng.Font.Bold = True
                para.Format.SpaceBefore = 12
                para.Format.SpaceAfter = 6

            elif "标题 2" in style_name or "Heading 2" in style_name:
                rng.Font.NameFarEast = "黑体"
                rng.Font.NameAscii = "Times New Roman"
                rng.Font.Size = 15
                rng.Font.Bold = True
                para.Format.SpaceBefore = 6
                para.Format.SpaceAfter = 6

            elif "标题 3" in style_name or "Heading 3" in style_name:
                rng.Font.NameFarEast = "黑体"
                rng.Font.NameAscii = "Times New Roman"
                rng.Font.Size = 12
                rng.Font.Bold = True

            else:
                # 正文段落
                rng.Font.NameFarEast = "宋体"
                rng.Font.NameAscii = "Times New Roman"
                rng.Font.Size = 12
                rng.Font.Bold = False
                para.Format.LineSpacingRule = 5       # wdLineSpaceMultiple
                para.Format.LineSpacing = 18          # 12pt × 1.5 = 18
                para.Format.FirstLineIndent = 24      # 2字符缩进

        doc.SaveAs(output_path)
        doc.Close()
        return {"success": True, "path": output_path}

    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        try:
            word.Quit()
        except:
            pass


def insert_toc_to_existing(doc_path, output_path=None):
    """
    给已有文档插入/更新可点击目录

    前提：文档中已正确应用标题1/2/3样式
    位置：插入到文档最前面（新建一页作为目录页）
    """
    if output_path is None:
        base, ext = os.path.splitext(doc_path)
        output_path = base + "_含目录版" + ext

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False

    try:
        doc = word.Documents.Open(doc_path)
        sel = word.Selection

        # 移动到文档最开始
        sel.HomeKey(Unit=6)  # wdStory

        # 插入目录标题+TOC字段（在所有内容之前）
        doc_range = doc.Range(0, 0)

        # 在文档最前插入目录字段
        field = doc.Fields.Add(Range=doc_range, Type=37)
        field.Code.Text = 'TOC \\o "1-3" \\h \\z \\u'
        field.Update()

        # 在目录前加"目录"标题
        title_range = doc.Range(0, 0)
        title_range.InsertBefore("目  录\n\n")

        # 在目录后加分页符
        # 找到TOC字段的结尾，插入分页符
        field_end = doc.Range(field.Code.Start, field.Code.End)
        # 简单方法：更新后在目录后面加分页符
        field.Update()

        doc.SaveAs(output_path)
        doc.Close()
        return {"success": True, "path": output_path}

    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        try:
            word.Quit()
        except:
            pass


# ============================================================
# 快速测试：生成一个示例论文
# ============================================================

DEMO_CONTENT = {
    "title": "圆锥直齿轮参数化建模系统的设计与实现",
    "author": "曾金昌",
    "major": "机械工程",
    "advisor": "指导教师姓名",
    "school": "xxx大学",
    "year": "2026",
    "abstract_zh": (
        "本文研究了基于Python和SolidWorks COM接口的圆锥直齿轮参数化建模系统。"
        "通过建立数学模型，实现了圆锥直齿轮的全参数化三维建模，"
        "并开发了图形用户界面，提高了设计效率。"
        "实验结果表明，该系统能够快速、准确地生成符合要求的三维模型。"
    ),
    "keywords_zh": ["圆锥直齿轮", "参数化建模", "SolidWorks", "Python", "COM接口"],
    "abstract_en": (
        "This paper studies a parametric modeling system for bevel spur gears "
        "based on Python and SolidWorks COM interface. By establishing a mathematical model, "
        "the fully parametric 3D modeling of bevel spur gears is realized, "
        "and a graphical user interface is developed to improve design efficiency."
    ),
    "keywords_en": ["bevel spur gear", "parametric modeling", "SolidWorks", "Python", "COM interface"],
    "chapters": [
        {
            "title": "第一章 绪论",
            "sections": [
                {
                    "title": "1.1 研究背景与意义",
                    "content": (
                        "圆锥直齿轮是机械传动系统中重要的传动元件，广泛应用于汽车、"
                        "航空、工程机械等领域。传统的齿轮设计方法依赖于设计人员的经验，"
                        "效率低下且容易出错。参数化建模技术的引入，可以显著提高设计效率。"
                    ),
                    "subsections": [
                        {
                            "title": "1.1.1 国内研究现状",
                            "content": "国内学者在参数化建模领域开展了大量研究工作，取得了一系列重要成果。"
                        },
                        {
                            "title": "1.1.2 国外研究现状",
                            "content": "国外在CAD参数化建模方面研究起步较早，形成了较为完善的理论体系。"
                        },
                    ]
                },
                {
                    "title": "1.2 研究目的与内容",
                    "content": (
                        "本文旨在开发一套完整的圆锥直齿轮参数化建模系统，"
                        "实现从参数输入到三维模型自动生成的全流程自动化。"
                    ),
                },
                {
                    "title": "1.3 本文结构",
                    "content": "全文共分五章，各章节内容安排如下：第一章为绪论...",
                },
            ]
        },
        {
            "title": "第二章 圆锥直齿轮理论基础",
            "sections": [
                {
                    "title": "2.1 圆锥直齿轮几何原理",
                    "content": "圆锥直齿轮的齿面是以渐开线为母线的渐开线面...",
                    "subsections": []
                },
                {
                    "title": "2.2 参数化建模数学模型",
                    "content": "建立完整的数学模型是参数化建模的核心，包括以下参数：模数m、齿数z、压力角α等。",
                    "subsections": []
                },
            ]
        },
        {
            "title": "第三章 系统设计与实现",
            "sections": [
                {
                    "title": "3.1 系统总体架构",
                    "content": "系统采用MVC架构，分为数据层、逻辑层和表示层三个层次。",
                    "subsections": []
                },
                {
                    "title": "3.2 Python-SolidWorks COM接口",
                    "content": "通过win32com.client.Dispatch(\"SldWorks.Application\")建立与SolidWorks的连接。",
                    "subsections": [
                        {"title": "3.2.1 COM接口初始化", "content": "初始化SolidWorks COM接口的代码实现..."},
                        {"title": "3.2.2 特征建模实现", "content": "利用COM接口创建齿轮特征的具体实现..."},
                    ]
                },
            ]
        },
        {
            "title": "第四章 实验验证与分析",
            "sections": [
                {
                    "title": "4.1 实验环境",
                    "content": "实验在Windows 11系统下进行，使用Python 3.10和SolidWorks 2023。",
                    "subsections": []
                },
                {
                    "title": "4.2 实验结果",
                    "content": "经过多组参数的测试，系统能够在3秒内完成标准圆锥直齿轮的三维建模。",
                    "subsections": []
                },
            ]
        },
        {
            "title": "第五章 结论与展望",
            "sections": [
                {
                    "title": "5.1 工作总结",
                    "content": "本文完成了圆锥直齿轮参数化建模系统的设计与开发，达到了预期目标。",
                    "subsections": []
                },
                {
                    "title": "5.2 未来展望",
                    "content": "未来工作将进一步扩展系统功能，支持更多类型的齿轮建模，并引入有限元分析模块。",
                    "subsections": []
                },
            ]
        },
    ],
    "references": [
        "[1] 吴宗泽, 罗圣国. 机械设计手册（第五版）[M]. 北京: 机械工业出版社, 2010.",
        "[2] 濮良贵, 纪名刚. 机械设计（第十版）[M]. 北京: 高等教育出版社, 2019.",
        "[3] 张铁山, 王大中. 基于SolidWorks的齿轮参数化设计[J]. 机械设计与制造, 2018(5): 45-48.",
        "[4] Li, W., Zhang, H. Parametric Modeling of Bevel Gears Using Python[J]. "
            "Journal of Mechanical Engineering, 2020, 56(3): 123-131.",
        "[5] Smith, J. CAD Automation Techniques[M]. New York: Springer, 2019.",
    ]
}


if __name__ == "__main__":
    print("=" * 60)
    print("学术论文自动生成技能 - 演示模式")
    print("=" * 60)

    output = os.path.join(DESKTOP, "示例论文_自动生成.docx")
    print(f"生成目标: {output}")
    print("正在启动Word...")

    result = create_thesis_from_dict(DEMO_CONTENT, "示例论文_自动生成.docx")

    if result["success"]:
        print(f"\n[PASS] 论文生成成功!")
        print(f"   路径: {result['path']}")
        print(f"\n使用说明:")
        print(f"   - 用Word打开文档")
        print(f"   - Ctrl+点击目录中的条目 → 跳转到对应章节")
        print(f"   - Alt+← → 返回上一位置")
        print(f"   - 右键目录 → 更新域 → 更新整个目录（内容修改后使用）")
    else:
        print(f"\n[ERROR] 生成失败:")
        print(result.get("error", "未知错误"))
        if "trace" in result:
            print(result["trace"])
