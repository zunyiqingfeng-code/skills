#!/usr/bin/env python3
"""
测试 CAD-MCP 服务器

这个脚本测试服务器是否能够正常启动和运行。
"""

import subprocess
import sys
import os
import time

def test_server_startup():
    """测试服务器启动"""
    print("=== 测试 CAD-MCP 服务器启动 ===")
    
    # 获取服务器脚本路径
    server_script = os.path.join(os.path.dirname(__file__), "src", "server.py")
    
    if not os.path.exists(server_script):
        print(f"✗ 服务器脚本不存在: {server_script}")
        return False
    
    try:
        print(f"启动服务器: {server_script}")
        
        # 使用 subprocess 启动服务器
        process = subprocess.Popen(
            [sys.executable, server_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8'
        )
        
        # 等待一段时间让服务器启动
        time.sleep(3)
        
        # 检查进程是否仍在运行
        if process.poll() is None:
            print("✓ 服务器正在运行")
            
            # 读取部分输出
            try:
                stdout, stderr = process.communicate(timeout=2)
                if stdout:
                    print("服务器输出:")
                    for line in stdout.split('\n')[:10]:  # 只显示前10行
                        if line.strip():
                            print(f"  {line}")
            except subprocess.TimeoutExpired:
                pass
            
            # 终止进程
            process.terminate()
            try:
                process.wait(timeout=5)
                print("✓ 服务器已正常关闭")
            except subprocess.TimeoutExpired:
                process.kill()
                print("⚠ 服务器被强制终止")
            
            return True
        else:
            # 进程已结束，读取错误输出
            stdout, stderr = process.communicate()
            print("✗ 服务器启动失败")
            if stderr:
                print("错误输出:")
                for line in stderr.split('\n')[:20]:
                    if line.strip():
                        print(f"  {line}")
            return False
            
    except Exception as e:
        print(f"✗ 启动服务器时出错: {e}")
        return False

def test_imports():
    """测试模块导入"""
    print("\n=== 测试模块导入 ===")
    
    modules_to_test = [
        ("mcp", "MCP 库"),
        ("pydantic", "Pydantic 库"),
        ("win32com.client", "Windows COM 客户端"),
        ("src.cad_controller", "CAD 控制器"),
        ("src.nlp_processor", "NLP 处理器"),
    ]
    
    all_passed = True
    
    for module_name, description in modules_to_test:
        try:
            if module_name.startswith("src."):
                # 添加 src 目录到路径
                src_dir = os.path.join(os.path.dirname(__file__), "src")
                if src_dir not in sys.path:
                    sys.path.insert(0, src_dir)
                
                # 导入模块
                if module_name == "src.cad_controller":
                    import cad_controller
                    print(f"✓ {description} 导入成功")
                elif module_name == "src.nlp_processor":
                    import nlp_processor
                    print(f"✓ {description} 导入成功")
            else:
                __import__(module_name)
                print(f"✓ {description} 导入成功")
        except ImportError as e:
            print(f"✗ {description} 导入失败: {e}")
            all_passed = False
        except Exception as e:
            print(f"✗ {description} 导入时出错: {e}")
            all_passed = False
    
    return all_passed

def check_dependencies():
    """检查依赖"""
    print("\n=== 检查依赖 ===")
    
    dependencies = [
        ("pywin32", ">=228"),
        ("mcp", ">=0.1.0"),
        ("pydantic", ">=2.0.0"),
    ]
    
    try:
        import pkg_resources
        
        all_met = True
        for package, version_spec in dependencies:
            try:
                dist = pkg_resources.get_distribution(package)
                if pkg_resources.require(f"{package}{version_spec}")[0]:
                    print(f"[OK] {package}{version_spec} 已安装 ({dist.version})")
                else:
                    print(f"[FAIL] {package}{version_spec} 版本不匹配 (当前: {dist.version})")
                    all_met = False
            except pkg_resources.DistributionNotFound:
                print(f"✗ {package} 未安装")
                all_met = False
            except pkg_resources.VersionConflict:
                print(f"✗ {package}{version_spec} 版本冲突")
                all_met = False
        
        return all_met
    except ImportError:
        print("⚠ 无法使用 pkg_resources 检查依赖")
        return True  # 假设依赖已安装

def main():
    """主函数"""
    print("CAD-MCP 服务器测试")
    print("=" * 50)
    
    # 检查依赖
    deps_ok = check_dependencies()
    
    # 测试导入
    imports_ok = test_imports()
    
    if deps_ok and imports_ok:
        print("\n" + "=" * 50)
        print("基本测试通过，可以启动服务器")
        print("=" * 50)
        
        # 询问是否测试服务器启动
        response = input("\n是否测试服务器启动？(y/n): ")
        if response.lower() == 'y':
            test_server_startup()
    else:
        print("\n" + "=" * 50)
        print("测试失败，请检查依赖和导入问题")
        print("=" * 50)
        
        if not deps_ok:
            print("\n安装依赖:")
            print("  pip install pywin32>=228 mcp>=0.1.0 pydantic>=2.0.0")
    
    print("\n测试完成")

if __name__ == "__main__":
    main()