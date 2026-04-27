#!/usr/bin/env python3
"""
测试直接控制CAD软件
"""

import win32com.client
import pythoncom
import os
import sys

def test_cad_connection():
    """测试CAD连接"""
    print("测试CAD连接...")
    
    try:
        # 初始化COM
        pythoncom.CoInitialize()
        
        # 尝试连接到已运行的AutoCAD实例
        try:
            print("尝试连接已运行的AutoCAD...")
            acad = win32com.client.GetActiveObject("AutoCAD.Application")
            print("✅ 成功连接到AutoCAD")
        except Exception as e:
            print(f"未找到运行的AutoCAD: {e}")
            print("尝试启动新实例...")
            acad = win32com.client.Dispatch("AutoCAD.Application")
            acad.Visible = True
            print("✅ 已启动AutoCAD新实例")
        
        # 检查文档
        print(f"文档数量: {acad.Documents.Count}")
        
        if acad.Documents.Count > 0:
            doc = acad.ActiveDocument
            print(f"当前文档: {doc.Name}")
        else:
            print("没有打开的文档")
            
        return acad
        
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return None

def open_existing_dwg(acad, filepath):
    """打开现有的DWG文件"""
    if not os.path.exists(filepath):
        print(f"❌ 文件不存在: {filepath}")
        return None
    
    try:
        print(f"打开文件: {filepath}")
        doc = acad.Documents.Open(filepath)
        print(f"✅ 已打开: {doc.Name}")
        return doc
    except Exception as e:
        print(f"❌ 打开失败: {e}")
        return None

def analyze_drawing(doc):
    """分析图纸内容"""
    try:
        print("\n图纸分析:")
        print(f"  文件名: {doc.Name}")
        print(f"  完整路径: {doc.FullName}")
        
        # 检查模型空间
        mspace = doc.ModelSpace
        print(f"  模型空间对象数量: {mspace.Count}")
        
        # 检查图层
        layers = doc.Layers
        print(f"  图层数量: {layers.Count}")
        
        # 列出图层
        print("  图层列表:")
        for i in range(min(layers.Count, 10)):  # 只显示前10个
            layer = layers.Item(i)
            print(f"    - {layer.Name}: 颜色={layer.color}, 线型={layer.Linetype}")
        
        if layers.Count > 10:
            print(f"    ... 还有{layers.Count-10}个图层")
            
        return True
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        return False

def main():
    print("=" * 60)
    print("CAD控制测试")
    print("=" * 60)
    
    # 要打开的DWG文件
    dwg_file = r"C:\Users\曾金昌\Desktop\CAD建模\沪蓉铁路唐家沱站接触网工程设计.dwg"
    
    # 测试CAD连接
    acad = test_cad_connection()
    if not acad:
        print("CAD连接失败，退出")
        return
    
    try:
        # 打开现有DWG文件
        doc = open_existing_dwg(acad, dwg_file)
        if not doc:
            print("尝试创建新文档...")
            doc = acad.Documents.Add()
            print(f"✅ 创建新文档: {doc.Name}")
        
        # 分析图纸
        if doc:
            analyze_drawing(doc)
            
            # 询问用户是否继续
            print("\n是否要进行绘图操作？(y/n)")
            response = input("> ").lower()
            if response == 'y':
                print("开始绘图操作...")
                # 这里可以添加具体的绘图代码
                # 例如：draw_contact_network(doc)
        
        # 保存选项
        print("\n是否保存文档？(y/n)")
        response = input("> ").lower()
        if response == 'y':
            save_path = r"C:\Users\曾金昌\Desktop\CAD建模\contact_network_design.dwg"
            doc.SaveAs(save_path)
            print(f"✅ 已保存到: {save_path}")
            
    except Exception as e:
        print(f"❌ 操作失败: {e}")
    finally:
        print("\n测试完成")
        
        # 清理
        try:
            pythoncom.CoUninitialize()
        except:
            pass

if __name__ == "__main__":
    main()