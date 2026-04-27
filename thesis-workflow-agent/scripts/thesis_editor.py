#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
论文编辑器模块
================
功能：提供毕业论文的编辑操作，包括内容重组、格式调整、章节管理
特性：
  [PASS] 基于Word COM接口的文档编辑
  [PASS] 章节增删改查和重排序
  [PASS] 内容替换和批量修改
  [PASS] 格式调整和样式应用
  [PASS] 目录更新和页码管理
"""

import win32com.client
import os
import re
import sys
from typing import Dict, List, Any, Optional, Tuple
from word_connect import WordConnection, cm_to_pt, pt_to_twips
from format_manager import FormatManager

# ============================================================
# 论文编辑器
# ============================================================

class ThesisEditor:
    """毕业论文编辑器"""
    
    def __init__(self, doc_path: str = None, visible: bool = False):
        """
        初始化论文编辑器
        
        参数：
            doc_path: str，文档路径（None则创建新文档）
            visible: bool，是否显示Word窗口
        """
        self.visible = visible
        self.word_conn = None
        self.document = None
        self.selection = None
        self.format_manager = None
        
        if doc_path:
            self.open_document(doc_path)
    
    def open_document(self, doc_path: str):
        """
        打开Word文档
        
        参数：
            doc_path: str，文档路径
        """
        if not os.path.exists(doc_path):
            raise FileNotFoundError(f"文档不存在: {doc_path}")
        
        self.word_conn = WordConnection(visible=self.visible)
        self.document = self.word_conn.open_document(doc_path)
        self.selection = self.word_conn.get_selection()
        
        # 创建格式管理器
        self.format_manager = FormatManager()
        
        print(f"[OK] 文档已打开: {doc_path}")
    
    def create_document(self):
        """创建新文档"""
        self.word_conn = WordConnection(visible=self.visible)
        self.document = self.word_conn.create_document()
        self.selection = self.word_conn.get_selection()
        
        # 创建格式管理器
        self.format_manager = FormatManager()
        
        print("[OK] 新文档已创建")
    
    def save_document(self, filepath: str = None, format_code: int = 16):
        """
        保存文档
        
        参数：
            filepath: str，保存路径（None则覆盖原文件）
            format_code: int，保存格式（16=.docx）
        
        返回：
            str，保存后的文件路径
        """
        if not self.word_conn or not self.document:
            raise Exception("没有打开的文档")
        
        return self.word_conn.save_document(filepath, format_code)
    
    def close_document(self, save_changes: bool = True):
        """关闭文档"""
        if self.word_conn:
            self.word_conn.close_document(save_changes)
            self.document = None
            self.selection = None
    
    def quit(self):
        """退出Word应用程序"""
        if self.word_conn:
            self.word_conn.quit()
            self.word_conn = None
            self.document = None
            self.selection = None
    
    # ============================================================
    # 章节管理
    # ============================================================
    
    def get_chapters(self) -> List[Dict[str, Any]]:
        """
        获取文档中的所有章节
        
        返回：
            list，章节信息列表
        """
        if not self.document:
            return []
        
        chapters = []
        current_chapter = None
        
        for i in range(1, self.document.Paragraphs.Count + 1):
            para = self.document.Paragraphs(i)
            style_name = para.Style.NameLocal
            
            # 检查是否为标题1样式
            if "标题 1" in style_name or "Heading 1" in style_name:
                # 保存前一章节
                if current_chapter:
                    chapters.append(current_chapter)
                
                # 开始新章节
                current_chapter = {
                    "index": len(chapters),
                    "title": para.Range.Text.strip(),
                    "style": style_name,
                    "paragraph_index": i,
                    "range_start": para.Range.Start,
                    "range_end": para.Range.End,
                    "sections": []
                }
            
            # 检查是否为标题2样式（小节）
            elif current_chapter and ("标题 2" in style_name or "Heading 2" in style_name):
                section = {
                    "title": para.Range.Text.strip(),
                    "style": style_name,
                    "paragraph_index": i,
                    "range_start": para.Range.Start,
                    "range_end": para.Range.End,
                    "subsections": []
                }
                current_chapter["sections"].append(section)
            
            # 检查是否为标题3样式（子小节）
            elif current_chapter and current_chapter["sections"] and ("标题 3" in style_name or "Heading 3" in style_name):
                subsection = {
                    "title": para.Range.Text.strip(),
                    "style": style_name,
                    "paragraph_index": i,
                    "range_start": para.Range.Start,
                    "range_end": para.Range.End
                }
                current_chapter["sections"][-1]["subsections"].append(subsection)
        
        # 添加最后一章
        if current_chapter:
            chapters.append(current_chapter)
        
        return chapters
    
    def add_chapter(self, title: str, content: str = "", position: int = -1):
        """
        添加新章节
        
        参数：
            title: str，章节标题
            content: str，章节内容
            position: int，插入位置（-1表示末尾）
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        # 保存当前位置
        original_position = self.selection.Range.Start
        
        try:
            if position >= 0:
                # 插入到指定位置
                chapters = self.get_chapters()
                if position < len(chapters):
                    # 在指定章节前插入
                    insert_pos = chapters[position]["range_start"]
                    self.selection.Start = insert_pos
                else:
                    # 插入到文档末尾
                    self.selection.EndOf(6)  # wdStory
            else:
                # 插入到文档末尾
                self.selection.EndOf(6)
            
            # 插入分页符（新章通常从新页开始）
            self.selection.InsertBreak(7)  # wdPageBreak
            
            # 添加章节标题
            self.selection.TypeText(title + "\n")
            
            # 应用标题1样式
            self.format_manager.set_style(self.selection, "标题 1")
            
            # 添加章节内容
            if content:
                self.selection.TypeText("\n")
                for line in content.split("\n"):
                    if line.strip():
                        self.selection.TypeText(line + "\n")
                        # 应用正文样式
                        last_para = self.document.Paragraphs(self.document.Paragraphs.Count)
                        self.format_manager.set_para_style(last_para, "正文")
            
            print(f"[OK] 章节已添加: {title}")
            
            # 恢复原始位置
            self.selection.Start = original_position
            
        except Exception as e:
            print(f"[FAIL] 添加章节失败: {e}")
            # 尝试恢复位置
            self.selection.Start = original_position
    
    def delete_chapter(self, chapter_index: int):
        """
        删除指定章节
        
        参数：
            chapter_index: int，章节索引
        """
        chapters = self.get_chapters()
        
        if chapter_index < 0 or chapter_index >= len(chapters):
            raise IndexError(f"章节索引无效: {chapter_index} (共{len(chapters)}章)")
        
        chapter = chapters[chapter_index]
        
        # 确定删除范围
        start_pos = chapter["range_start"]
        if chapter_index + 1 < len(chapters):
            # 删除到下一章之前
            end_pos = chapters[chapter_index + 1]["range_start"]
        else:
            # 删除到文档末尾
            end_pos = self.document.Range().End
        
        # 创建范围并删除
        delete_range = self.document.Range(start_pos, end_pos)
        delete_range.Delete()
        
        print(f"[OK] 章节已删除: {chapter['title']}")
    
    def move_chapter(self, from_index: int, to_index: int):
        """
        移动章节位置
        
        参数：
            from_index: int，原章节索引
            to_index: int，目标位置索引
        """
        if from_index == to_index:
            return
        
        chapters = self.get_chapters()
        
        if from_index < 0 or from_index >= len(chapters):
            raise IndexError(f"原章节索引无效: {from_index}")
        if to_index < 0 or to_index >= len(chapters):
            raise IndexError(f"目标位置索引无效: {to_index}")
        
        # 获取章节内容
        chapter = chapters[from_index]
        if from_index + 1 < len(chapters):
            end_pos = chapters[from_index + 1]["range_start"]
        else:
            end_pos = self.document.Range().End
        
        chapter_range = self.document.Range(chapter["range_start"], end_pos)
        chapter_content = chapter_range.Text
        
        # 删除原章节
        chapter_range.Delete()
        
        # 重新获取章节（因为索引可能已变化）
        chapters = self.get_chapters()
        
        # 确定插入位置
        if to_index >= len(chapters):
            # 插入到末尾
            self.selection.EndOf(6)
        else:
            # 插入到指定章节前
            insert_pos = chapters[to_index]["range_start"]
            self.selection.Start = insert_pos
        
        # 插入章节内容
        self.selection.InsertAfter(chapter_content)
        
        print(f"[OK] 章节已移动: {chapter['title']} 从位置{from_index}移动到{to_index}")
    
    def update_chapter_title(self, chapter_index: int, new_title: str):
        """
        更新章节标题
        
        参数：
            chapter_index: int，章节索引
            new_title: str，新标题
        """
        chapters = self.get_chapters()
        
        if chapter_index < 0 or chapter_index >= len(chapters):
            raise IndexError(f"章节索引无效: {chapter_index}")
        
        chapter = chapters[chapter_index]
        title_range = self.document.Range(chapter["range_start"], chapter["range_end"])
        
        # 更新标题文本
        title_range.Text = new_title + "\r"
        
        print(f"[OK] 章节标题已更新: {chapter['title']} -> {new_title}")
    
    # ============================================================
    # 内容编辑
    # ============================================================
    
    def replace_text(self, old_text: str, new_text: str, match_case: bool = False, match_whole_word: bool = False):
        """
        替换文档中的文本
        
        参数：
            old_text: str，要替换的文本
            new_text: str，替换后的文本
            match_case: bool，是否区分大小写
            match_whole_word: bool，是否全字匹配
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        # 使用Word的查找替换功能
        find_obj = self.selection.Find
        find_obj.ClearFormatting()
        find_obj.Replacement.ClearFormatting()
        
        find_obj.Text = old_text
        find_obj.Replacement.Text = new_text
        find_obj.Forward = True
        find_obj.Wrap = 1  # wdFindContinue
        find_obj.Format = False
        find_obj.MatchCase = match_case
        find_obj.MatchWholeWord = match_whole_word
        
        # 执行替换
        replaced = find_obj.Execute(Replace=2)  # wdReplaceAll
        
        if replaced:
            print(f"[OK] 文本替换完成: '{old_text}' -> '{new_text}'")
        else:
            print(f"[WARN] 未找到匹配文本: '{old_text}'")
    
    def insert_content(self, content: str, position: str = "end", style: str = "正文"):
        """
        插入内容
        
        参数：
            content: str，要插入的内容
            position: str，插入位置（"start", "end", "current"）
            style: str，段落样式
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        # 定位插入位置
        if position == "start":
            self.selection.Start = 0
        elif position == "end":
            self.selection.EndOf(6)  # wdStory
        # "current" 使用当前位置
        
        # 插入内容
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if line.strip() or i == len(lines) - 1:
                self.selection.TypeText(line + ("\n" if i < len(lines) - 1 else ""))
                
                # 应用样式
                if style:
                    try:
                        self.format_manager.set_style(self.selection, style)
                    except:
                        pass
        
        print(f"[OK] 内容已插入 ({len(lines)}行)")
    
    def delete_content(self, start_pos: int = None, end_pos: int = None):
        """
        删除指定范围的内容
        
        参数：
            start_pos: int，起始位置（字符索引）
            end_pos: int，结束位置（字符索引）
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        if start_pos is None or end_pos is None:
            # 删除当前选择的内容
            if self.selection.Text.strip():
                self.selection.Delete()
                print("[OK] 当前选择内容已删除")
            else:
                print("[WARN] 没有选择内容")
            return
        
        # 删除指定范围
        delete_range = self.document.Range(start_pos, end_pos)
        if delete_range.Text.strip():
            delete_range.Delete()
            print(f"[OK] 指定范围内容已删除 ({start_pos}-{end_pos})")
        else:
            print(f"[WARN] 指定范围没有内容")
    
    # ============================================================
    # 格式调整
    # ============================================================
    
    def apply_format_spec(self, format_spec_path: str = None):
        """
        应用格式规范
        
        参数：
            format_spec_path: str，格式规范文件路径
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        try:
            # 创建或更新格式管理器
            if format_spec_path:
                self.format_manager = FormatManager(format_spec_path)
            elif not self.format_manager:
                self.format_manager = FormatManager()
            
            # 应用页面设置
            self.format_manager.apply_page_setup(self.document)
            
            # 应用段落格式
            success = self.format_manager.apply_format_to_document(self.document)
            
            if success:
                print("[OK] 格式规范已应用")
            else:
                print("[WARN] 格式应用部分失败，请检查文档")
                
        except Exception as e:
            print(f"[FAIL] 格式应用失败: {e}")
    
    def normalize_styles(self):
        """标准化文档样式（修复样式应用）"""
        if not self.document:
            raise Exception("没有打开的文档")
        
        try:
            # 遍历所有段落，确保样式正确应用
            for i in range(1, self.document.Paragraphs.Count + 1):
                para = self.document.Paragraphs(i)
                style_name = para.Style.NameLocal
                
                # 根据样式名称应用对应的格式
                if "标题 1" in style_name or "Heading 1" in style_name:
                    self.format_manager.apply_font(para.Range, "heading1", bold=True)
                    self.format_manager.apply_paragraph_format(para, "heading1")
                
                elif "标题 2" in style_name or "Heading 2" in style_name:
                    self.format_manager.apply_font(para.Range, "heading2", bold=True)
                    self.format_manager.apply_paragraph_format(para, "heading2")
                
                elif "标题 3" in style_name or "Heading 3" in style_name:
                    self.format_manager.apply_font(para.Range, "heading3", bold=True)
                    self.format_manager.apply_paragraph_format(para, "heading3")
                
                else:
                    # 正文段落
                    self.format_manager.apply_font(para.Range, "body")
                    self.format_manager.apply_paragraph_format(para, "body")
            
            print("[OK] 样式标准化完成")
            
        except Exception as e:
            print(f"[FAIL] 样式标准化失败: {e}")
    
    def update_table_of_contents(self):
        """更新目录"""
        if not self.document:
            raise Exception("没有打开的文档")
        
        try:
            # 查找并更新所有TOC字段
            updated = 0
            for field in self.document.Fields:
                if field.Type == 37:  # wdFieldTOC
                    field.Update()
                    updated += 1
            
            if updated > 0:
                print(f"[OK] 目录已更新 ({updated}个TOC字段)")
            else:
                print("[WARN] 未找到TOC字段，可能需要插入目录")
                
        except Exception as e:
            print(f"[FAIL] 目录更新失败: {e}")
    
    def insert_table_of_contents(self, levels: str = "1-3"):
        """
        插入目录
        
        参数：
            levels: str，包含的标题级别（如"1-3"）
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        try:
            # 移动到文档开始位置
            self.selection.HomeKey(Unit=6)  # wdStory
            
            # 插入目录标题
            self.selection.TypeText("目  录\n\n")
            title_para = self.document.Paragraphs(self.document.Paragraphs.Count - 1)
            self.format_manager.apply_font(title_para.Range, "heading1", bold=True)
            title_para.Format.Alignment = 1  # 居中
            
            # 插入TOC字段
            field = self.document.Fields.Add(Range=self.selection.Range, Type=37)
            field.Code.Text = f'TOC \\o "{levels}" \\h \\z \\u'
            field.Update()
            
            # 在目录后插入分页符
            self.selection.InsertBreak(7)
            
            print(f"[OK] 目录已插入 (包含{levels}级标题)")
            
        except Exception as e:
            print(f"[FAIL] 目录插入失败: {e}")
    
    # ============================================================
    # 文档操作
    # ============================================================
    
    def export_to_pdf(self, pdf_path: str = None):
        """
        导出为PDF
        
        参数：
            pdf_path: str，PDF文件路径
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        if pdf_path is None:
            # 基于原文档路径生成PDF路径
            doc_path = self.document.FullName
            pdf_path = os.path.splitext(doc_path)[0] + ".pdf"
        
        try:
            # 保存为PDF（格式代码17）
            self.document.SaveAs(pdf_path, FileFormat=17)
            print(f"[OK] 已导出为PDF: {pdf_path}")
            
        except Exception as e:
            print(f"[FAIL] PDF导出失败: {e}")
    
    def print_document(self, copies: int = 1, pages: str = ""):
        """
        打印文档
        
        参数：
            copies: int，打印份数
            pages: str，打印页码（如"1-3,5"）
        """
        if not self.document:
            raise Exception("没有打开的文档")
        
        try:
            # 设置打印参数
            self.document.PrintOut(
                Background=False,
                Append=False,
                Range=0,  # wdPrintAllDocument
                OutputFileName="",
                From="",
                To="",
                Item=0,  # wdPrintDocumentContent
                Copies=copies,
                Pages=pages,
                PageType=0,  # wdPrintAllPages
                PrintToFile=False,
                Collate=True,
                ActivePrinterMacGX=False,
                ManualDuplexPrint=False,
                PrintZoomColumn=0,
                PrintZoomRow=0,
                PrintZoomPaperWidth=0,
                PrintZoomPaperHeight=0
            )
            
            print(f"[OK] 打印任务已发送 ({copies}份)")
            
        except Exception as e:
            print(f"[FAIL] 打印失败: {e}")

# ============================================================
# 快捷函数
# ============================================================

def open_thesis_editor(doc_path: str = None, visible: bool = False) -> ThesisEditor:
    """
    打开论文编辑器
    
    参数：
        doc_path: str，文档路径
        visible: bool，是否显示Word窗口
    
    返回：
        ThesisEditor对象
    """
    return ThesisEditor(doc_path, visible)

def analyze_and_edit(doc_path: str, operations: List[Dict[str, Any]], output_path: str = None):
    """
    分析并编辑文档
    
    参数：
        doc_path: str，文档路径
        operations: list，编辑操作列表
        output_path: str，输出文件路径
    
    返回：
        dict，操作结果
    """
    result = {
        "success": False,
        "operations_performed": 0,
        "errors": [],
        "output_path": None
    }
    
    editor = None
    
    try:
        # 打开文档
        editor = ThesisEditor(doc_path, visible=False)
        
        # 执行操作
        for i, op in enumerate(operations):
            op_type = op.get("type", "")
            op_params = op.get("params", {})
            
            try:
                if op_type == "add_chapter":
                    editor.add_chapter(**op_params)
                elif op_type == "delete_chapter":
                    editor.delete_chapter(**op_params)
                elif op_type == "move_chapter":
                    editor.move_chapter(**op_params)
                elif op_type == "update_chapter_title":
                    editor.update_chapter_title(**op_params)
                elif op_type == "replace_text":
                    editor.replace_text(**op_params)
                elif op_type == "apply_format":
                    editor.apply_format_spec(**op_params)
                elif op_type == "normalize_styles":
                    editor.normalize_styles()
                elif op_type == "update_toc":
                    editor.update_table_of_contents()
                elif op_type == "insert_toc":
                    editor.insert_table_of_contents(**op_params)
                else:
                    print(f"[WARN] 未知操作类型: {op_type}")
                    continue
                
                result["operations_performed"] += 1
                
            except Exception as e:
                error_msg = f"操作 {i+1} ({op_type}) 失败: {e}"
                result["errors"].append(error_msg)
                print(f"[FAIL] {error_msg}")
        
        # 保存文档
        if output_path:
            saved_path = editor.save_document(output_path)
            result["output_path"] = saved_path
        else:
            saved_path = editor.save_document()
            result["output_path"] = saved_path
        
        result["success"] = True
        
    except Exception as e:
        result["errors"].append(f"编辑器初始化失败: {e}")
    
    finally:
        if editor:
            editor.close_document(save_changes=True)
            editor.quit()
    
    return result

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试论文编辑器模块...")
    
    try:
        # 创建测试文档
        test_doc = "test_thesis_editor.docx"
        
        # 创建编辑器并新建文档
        editor = ThesisEditor(visible=False)
        editor.create_document()
        
        # 添加章节
        editor.add_chapter("第一章 绪论", "这是绪论章节的内容。")
        editor.add_chapter("第二章 文献综述", "这是文献综述的内容。")
        
        # 获取章节信息
        chapters = editor.get_chapters()
        print(f"[OK] 文档包含 {len(chapters)} 个章节")
        for i, chapter in enumerate(chapters):
            print(f"  第{i+1}章: {chapter['title']}")
        
        # 更新章节标题
        if chapters:
            editor.update_chapter_title(0, "第一章 引言")
        
        # 应用格式
        editor.apply_format_spec()
        
        # 插入目录
        editor.insert_table_of_contents()
        
        # 保存文档
        editor.save_document(test_doc)
        print(f"[OK] 测试文档已保存: {test_doc}")
        
        # 清理
        editor.close_document()
        editor.quit()
        
        # 删除测试文件
        import os
        if os.path.exists(test_doc):
            os.remove(test_doc)
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()