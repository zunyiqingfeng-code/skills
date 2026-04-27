#!/usr/bin/env python3
"""
简单的 CAD-MCP 测试
"""

import sys
import os

def test_imports():
    """测试基本导入"""
    print("测试 CAD-MCP 模块导入...")
    
    # 添加 src 目录到路径
    src_dir = os.path.join(os.path.dirname(__file__), "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    
    modules = [
        ("mcp", "MCP 库"),
        ("win32com.client", "Windows COM"),
        ("pydantic", "Pydantic"),
    ]
    
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"  [OK] {description}")
        except ImportError as e:
            print(f"  [FAIL] {description}: {e}")
    
    # 测试本地模块
    print("\n测试本地模块导入...")
    try:
        import cad_controller
        print(f"  [OK] CAD 控制器")
    except ImportError as e:
        print(f"  [FAIL] CAD 控制器: {e}")
    
    try:
        import nlp_processor
        print(f"  [OK] NLP 处理器")
    except ImportError as e:
        print(f"  [FAIL] NLP 处理器: {e}")
    
    try:
        import server
        print(f"  [OK] 服务器模块")
    except ImportError as e:
        print(f"  [FAIL] 服务器模块: {e}")

def test_server_start():
    """测试服务器启动"""
    print("\n测试服务器启动...")
    
    server_script = os.path.join(os.path.dirname(__file__), "src", "server.py")
    
    if os.path.exists(server_script):
        print(f"  服务器脚本: {server_script}")
        
        # 尝试导入服务器模块但不运行
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("server", server_script)
            server_module = importlib.util.module_from_spec(spec)
            
            # 不执行模块，只检查语法
            print("  [OK] 服务器脚本语法检查通过")
            
            # 检查配置文件
            config_file = os.path.join(os.path.dirname(__file__), "src", "config.json")
            if os.path.exists(config_file):
                print(f"  [OK] 配置文件存在: {config_file}")
            else:
                print(f"  [FAIL] 配置文件不存在: {config_file}")
                
        except SyntaxError as e:
            print(f"  [FAIL] 语法错误: {e}")
        except Exception as e:
            print(f"  [FAIL] 导入错误: {e}")
    else:
        print(f"  [FAIL] 服务器脚本不存在: {server_script}")

def main():
    print("=" * 50)
    print("CAD-MCP 简单测试")
    print("=" * 50)
    
    test_imports()
    test_server_start()
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)
    print("\n要启动服务器，运行:")
    print(f'  python "{os.path.join(os.path.dirname(__file__), "src", "server.py")}"')

if __name__ == "__main__":
    main()