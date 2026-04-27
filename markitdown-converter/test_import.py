#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试MarkItDown导入和基本功能
"""

import sys
import os
from pathlib import Path

print("测试MarkItDown导入...")
print("="*60)

# 添加技能脚本目录到路径
skill_dir = Path(__file__).parent
sys.path.insert(0, str(skill_dir))

# 1. 测试markitdown包导入
print("\n1. 测试markitdown包导入...")
try:
    # 添加markitdown包路径
    repo_dir = skill_dir / "repo"
    markitdown_src_dir = repo_dir / "packages" / "markitdown" / "src"
    sys.path.insert(0, str(markitdown_src_dir))
    
    print(f"添加路径: {markitdown_src_dir}")
    
    from markitdown import MarkItDown
    print(f"[OK] 成功导入MarkItDown")
    
    # 尝试获取版本
    try:
        from markitdown import __version__
        print(f"  MarkItDown版本: {__version__}")
    except:
        print(f"  MarkItDown版本: 未知")
        
except ImportError as e:
    print(f"[ERROR] 导入MarkItDown失败: {e}")
    print(f"  尝试的路径: {markitdown_src_dir}")
    
    # 尝试从pip安装的包导入
    try:
        # 从系统路径导入
        import markitdown
        print(f"[OK] 从系统路径导入MarkItDown成功")
    except ImportError:
        print(f"[ERROR] 系统路径中也没有markitdown包")
        print(f"  请运行: pip install 'markitdown[all]'")

# 2. 测试技能脚本导入
print("\n2. 测试技能脚本导入...")
try:
    from scripts.markitdown_wrapper import MarkItDownWrapper
    print(f"[OK] 成功导入MarkItDownWrapper")
    
    from scripts.tool_registry import markitdown_convert_file
    print(f"[OK] 成功导入markitdown_convert_file")
    
    from scripts import __version__ as skill_version
    print(f"[OK] 技能版本: {skill_version}")
    
except ImportError as e:
    print(f"[ERROR] 导入技能脚本失败: {e}")

# 3. 测试基本功能
print("\n3. 测试基本功能...")
try:
    # 创建一个测试文件
    test_file = Path("test_import.txt")
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("# 测试文件\n\n这是一个测试文件。")
    
    print(f"创建测试文件: {test_file}")
    
    # 测试转换功能
    from scripts.markitdown_wrapper import convert_file
    
    result = convert_file(test_file)
    
    if result.get("success"):
        print(f"[OK] 文件转换测试成功")
        print(f"  处理时间: {result.get('processing_time', 0):.2f}秒")
        print(f"  文本长度: {len(result.get('text_content', ''))}字符")
    else:
        print(f"[ERROR] 文件转换测试失败: {result.get('error')}")
    
    # 清理
    if test_file.exists():
        test_file.unlink()
    
except Exception as e:
    print(f"[ERROR] 功能测试失败: {e}")

# 4. 测试工具函数
print("\n4. 测试工具函数...")
try:
    from scripts.tool_registry import markitdown_get_info
    
    info = markitdown_get_info()
    
    if info.get("success"):
        print(f"[OK] 获取技能信息成功")
        print(f"  技能名称: {info.get('skill_name')}")
        print(f"  MarkItDown可用: {info.get('markitdown_available')}")
        print(f"  支持格式数: {len(info.get('supported_formats', []))}")
    else:
        print(f"[ERROR] 获取技能信息失败: {info.get('error')}")
        
except Exception as e:
    print(f"[ERROR] 工具函数测试失败: {e}")

# 5. 测试插件系统
print("\n5. 测试插件系统...")
try:
    from scripts.tool_registry import markitdown_list_plugins
    
    plugins = markitdown_list_plugins()
    
    if plugins.get("success"):
        plugin_count = plugins.get("plugin_count", 0)
        print(f"[OK] 插件系统检查成功")
        print(f"  可用插件数: {plugin_count}")
        
        if plugin_count > 0:
            for plugin in plugins.get("available_plugins", []):
                print(f"    - {plugin}")
    else:
        print(f"[ERROR] 插件系统检查失败: {plugins.get('error')}")
        
except Exception as e:
    print(f"[ERROR] 插件系统测试失败: {e}")

print("\n" + "="*60)
print("导入测试完成!")
print("="*60)

# 总结
print("\n总结:")
if 'markitdown' in sys.modules:
    print("[OK] MarkItDown包导入成功")
else:
    print("[ERROR] MarkItDown包导入失败")
    
# 检查模块
modules_found = []
for module_name in sys.modules:
    if 'markitdown' in module_name:
        modules_found.append(module_name)

if modules_found:
    print(f"[OK] 找到markitdown相关模块: {', '.join(modules_found[:3])}")

print("\n下一步:")
print("1. 运行依赖安装: python install_dependencies.py")
print("2. 查看基本示例: python examples/basic_conversion.py")
print("3. 查看高级示例: python examples/advanced_options.py")