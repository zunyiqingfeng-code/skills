#!/usr/bin/env python3
"""
CAD-MCP 基本使用示例

这个示例展示如何直接使用 CAD-MCP 的功能。
"""

import sys
import os

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from cad_controller import CADController
from nlp_processor import NLPProcessor

def test_cad_connection():
    """测试 CAD 连接"""
    print("=== 测试 CAD 连接 ===")
    
    try:
        # 创建 CAD 控制器
        cad = CADController()
        
        # 启动 CAD
        success = cad.start_cad()
        if success:
            print("✓ CAD 连接成功")
            
            # 测试绘制一个简单的图形
            print("\n=== 测试绘图功能 ===")
            
            # 绘制一条线
            result = cad.draw_line(
                start_point=(0, 0),
                end_point=(100, 100),
                layer="0",
                color=1  # 红色
            )
            print(f"✓ 绘制直线: {result}")
            
            # 绘制一个圆
            result = cad.draw_circle(
                center=(200, 200),
                radius=50,
                layer="0",
                color=5  # 蓝色
            )
            print(f"✓ 绘制圆形: {result}")
            
            # 保存图纸
            result = cad.save_drawing("test_drawing.dwg")
            print(f"✓ 保存图纸: {result}")
            
            # 关闭 CAD
            cad.close_cad()
            print("✓ CAD 已关闭")
        else:
            print("✗ CAD 连接失败")
            
    except Exception as e:
        print(f"✗ 错误: {e}")

def test_nlp_processing():
    """测试自然语言处理"""
    print("\n=== 测试自然语言处理 ===")
    
    try:
        nlp = NLPProcessor()
        
        # 测试自然语言命令解析
        test_commands = [
            "画一个红色的圆，半径为50，圆心在(100,100)",
            "画一条从(0,0)到(200,200)的线",
            "画一个200x150的矩形",
            "添加文字'设计说明'到(50,50)"
        ]
        
        for cmd in test_commands:
            print(f"\n命令: {cmd}")
            
            # 解析命令
            parsed = nlp.parse_command(cmd)
            print(f"解析结果: {parsed}")
            
            # 提取参数
            shape = nlp.extract_shape_from_command(cmd)
            color = nlp.extract_color_from_command(cmd)
            print(f"形状: {shape}, 颜色: {color}")
            
    except Exception as e:
        print(f"✗ 错误: {e}")

def main():
    """主函数"""
    print("CAD-MCP 使用示例")
    print("=" * 50)
    
    # 测试自然语言处理（不需要 CAD 运行）
    test_nlp_processing()
    
    print("\n" + "=" * 50)
    print("注意: CAD 连接测试需要 CAD 软件运行")
    print("要测试 CAD 功能，请先运行 CAD 软件")
    print("=" * 50)
    
    # 询问用户是否测试 CAD 连接
    response = input("\n是否测试 CAD 连接？(y/n): ")
    if response.lower() == 'y':
        test_cad_connection()

if __name__ == "__main__":
    main()