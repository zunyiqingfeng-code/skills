#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Word COM接口连接模块
=======================
功能：提供Word应用程序连接、基础操作和工具函数
特性：
  [PASS] Word应用程序连接（前台/后台）
  [PASS] 文档打开/保存/关闭操作
  [PASS] 基础Range和Selection操作
  [PASS] 单位转换工具函数
  [PASS] 错误处理和资源管理
"""

import win32com.client
import os
import sys
import traceback

# ============================================================
# 单位转换工具函数
# ============================================================

def cm_to_pt(cm):
    """厘米 → 磅 (1cm = 28.35pt)"""
    return cm * 28.35

def pt_to_twips(pt):
    """磅 → Twips (1pt = 20 twips)，win32com部分属性用Twips"""
    return pt * 20

def pt_to_cm(pt):
    """磅 → 厘米"""
    return pt / 28.35

def twips_to_pt(twips):
    """Twips → 磅"""
    return twips / 20

# ============================================================
# Word连接管理
# ============================================================

def connect_word(visible=False, version="auto"):
    """
    连接Word应用程序
    
    参数：
        visible: bool，是否显示Word窗口（默认False后台运行）
        version: str，Word版本号，"auto"自动检测
    
    返回：
        tuple: (word_app, doc) Word应用程序对象和活动文档
    """
    try:
        # 尝试获取已运行的Word实例
        try:
            word_app = win32com.client.GetActiveObject("Word.Application")
            print("[OK] 连接到已运行的Word实例")
        except:
            # 创建新实例
            word_app = win32com.client.Dispatch("Word.Application")
            print("[OK] 启动新的Word实例")
        
        word_app.Visible = visible
        doc = word_app.Documents.Add()
        
        return word_app, doc
        
    except Exception as e:
        raise Exception(f"Word连接失败: {e}")

def create_word_instance(visible=False):
    """
    创建新的Word实例（简化版）
    
    返回：
        Word.Application对象
    """
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = visible
    return word

def open_document(word_app, filepath, read_only=False):
    """
    打开Word文档
    
    参数：
        word_app: Word.Application对象
        filepath: str，文档路径
        read_only: bool，是否只读打开
    
    返回：
        Document对象
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"文档不存在: {filepath}")
    
    doc = word_app.Documents.Open(
        FileName=filepath,
        ReadOnly=read_only
    )
    return doc

def save_document(doc, filepath=None, format_code=16):
    """
    保存Word文档
    
    参数：
        doc: Document对象
        filepath: str，保存路径（None则保存到原路径）
        format_code: int，保存格式（16=.docx, 17=.pdf等）
    
    返回：
        保存后的文档路径
    """
    if filepath is None:
        filepath = doc.FullName
    
    doc.SaveAs(filepath, FileFormat=format_code)
    return filepath

def close_document(doc, save_changes=True):
    """
    关闭Word文档
    
    参数：
        doc: Document对象
        save_changes: bool，是否保存更改
    """
    doc.Close(SaveChanges=save_changes)

def quit_word(word_app):
    """
    退出Word应用程序
    
    参数：
        word_app: Word.Application对象
    """
    try:
        word_app.Quit()
    except:
        pass

# ============================================================
# Word连接器类（面向对象接口）
# ============================================================

class WordConnection:
    """Word连接器类，管理Word应用程序连接和基础操作"""
    
    def __init__(self, visible=False):
        """
        初始化Word连接
        
        参数：
            visible: bool，是否显示Word窗口
        """
        self.word = win32com.client.Dispatch("Word.Application")
        self.word.Visible = visible
        self.doc = None
        self.sel = None
    
    def create_document(self):
        """创建新文档"""
        self.doc = self.word.Documents.Add()
        self.sel = self.word.Selection
        return self.doc
    
    def open_document(self, filepath, read_only=False):
        """
        打开现有文档
        
        参数：
            filepath: str，文档路径
            read_only: bool，是否只读打开
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文档不存在: {filepath}")
        
        self.doc = self.word.Documents.Open(
            FileName=filepath,
            ReadOnly=read_only
        )
        self.sel = self.word.Selection
        return self.doc
    
    def save_document(self, filepath=None, format_code=16):
        """
        保存文档
        
        参数：
            filepath: str，保存路径
            format_code: int，保存格式
        """
        if self.doc is None:
            raise Exception("没有打开的文档")
        
        if filepath is None:
            filepath = self.doc.FullName
        
        self.doc.SaveAs(filepath, FileFormat=format_code)
        return filepath
    
    def close_document(self, save_changes=True):
        """关闭当前文档"""
        if self.doc is not None:
            self.doc.Close(SaveChanges=save_changes)
            self.doc = None
            self.sel = None
    
    def quit(self):
        """退出Word应用程序"""
        try:
            if self.doc is not None:
                self.close_document(save_changes=False)
            self.word.Quit()
        except:
            pass
    
    def get_selection(self):
        """获取当前选择区域"""
        return self.word.Selection
    
    def get_range(self, start=0, end=0):
        """
        获取文档范围
        
        参数：
            start: int，起始位置
            end: int，结束位置
        """
        if self.doc is None:
            raise Exception("没有打开的文档")
        
        return self.doc.Range(start, end)
    
    def insert_text(self, text):
        """
        在当前光标位置插入文本
        
        参数：
            text: str，要插入的文本
        """
        if self.sel is None:
            self.sel = self.word.Selection
        
        self.sel.TypeText(text)
    
    def insert_break(self, break_type=7):
        """
        插入分页符
        
        参数：
            break_type: int，分页符类型（7=分页符）
        """
        if self.sel is None:
            self.sel = self.word.Selection
        
        self.sel.InsertBreak(break_type)
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口，确保资源清理"""
        self.quit()

# ============================================================
# 快捷函数
# ============================================================

def with_word_connection(visible=False):
    """
    创建Word连接的上下文管理器
    
    示例：
        with with_word_connection(visible=False) as conn:
            conn.create_document()
            conn.insert_text("Hello World")
            conn.save_document("test.docx")
    """
    return WordConnection(visible=visible)

# ============================================================
# 测试代码
# ============================================================

# 兼容性别名
WordConnect = WordConnection

if __name__ == "__main__":
    print("测试Word连接模块...")
    
    try:
        # 测试工具函数
        print(f"2.54cm = {cm_to_pt(2.54):.2f}pt")
        print(f"12pt = {pt_to_twips(12)} twips")
        
        # 测试连接
        conn = WordConnection(visible=False)
        print("[OK] Word连接成功")
        
        conn.create_document()
        print("[OK] 文档创建成功")
        
        conn.insert_text("Hello World! 这是一个测试文档。\n")
        print("[OK] 文本插入成功")
        
        conn.save_document("test_word_connect.docx")
        print("[OK] 文档保存成功: test_word_connect.docx")
        
        conn.quit()
        print("[OK] Word已关闭")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        traceback.print_exc()