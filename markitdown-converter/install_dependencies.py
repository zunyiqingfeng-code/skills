#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MarkItDown转换技能依赖安装脚本
自动检查并安装所需的Python依赖
"""

import sys
import subprocess
import importlib
import platform
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    print("检查Python版本...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"✗ Python版本过低: {sys.version}")
        print("MarkItDown需要Python 3.10或更高版本")
        return False
    
    print(f"✓ Python版本符合要求: {sys.version}")
    return True

def check_dependency(package_name, import_name=None):
    """检查单个依赖是否已安装"""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"  ✓ {package_name}")
        return True
    except ImportError:
        print(f"  ✗ {package_name}")
        return False

def check_core_dependencies():
    """检查核心依赖"""
    print("\n检查核心依赖...")
    
    dependencies = [
        ("markitdown", "markitdown"),
        ("beautifulsoup4", "bs4"),
        ("requests", "requests"),
        ("markdownify", "markdownify"),
        ("charset-normalizer", "charset_normalizer"),
    ]
    
    all_installed = True
    for package, import_name in dependencies:
        if not check_dependency(package, import_name):
            all_installed = False
    
    return all_installed

def check_optional_dependencies():
    """检查可选依赖"""
    print("\n检查可选依赖...")
    
    # 按功能分组
    dependency_groups = {
        "PDF支持": ["pdfminer.six", "pdfplumber"],
        "Word支持": ["mammoth", "lxml"],
        "Excel支持": ["pandas", "openpyxl"],
        "PowerPoint支持": ["python-pptx"],
        "音频转录": ["pydub", "SpeechRecognition"],
        "Azure服务": ["azure-ai-documentintelligence", "azure-identity"],
        "YouTube转录": ["youtube_transcript_api"],
    }
    
    installed_groups = {}
    
    for group_name, packages in dependency_groups.items():
        print(f"\n{group_name}:")
        group_installed = True
        
        for package in packages:
            import_name = package.replace('-', '_')
            if not check_dependency(package, import_name):
                group_installed = False
        
        installed_groups[group_name] = group_installed
    
    return installed_groups

def install_dependency(package_spec):
    """安装单个依赖"""
    print(f"正在安装: {package_spec}")
    
    try:
        # 使用pip安装
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package_spec],
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )
        
        if result.returncode == 0:
            print(f"  ✓ 安装成功: {package_spec}")
            return True
        else:
            print(f"  ✗ 安装失败: {package_spec}")
            print(f"    错误: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"  ✗ 安装超时: {package_spec}")
        return False
    except Exception as e:
        print(f"  ✗ 安装异常: {package_spec}")
        print(f"    异常: {e}")
        return False

def install_core_dependencies():
    """安装核心依赖"""
    print("\n安装核心依赖...")
    
    # 安装markitdown[all]（包含大部分依赖）
    print("\n安装markitdown[all]（推荐）...")
    if install_dependency("markitdown[all]"):
        print("✓ markitdown[all]安装完成")
        return True
    else:
        print("⚠ markitdown[all]安装失败，尝试安装基本版本...")
        return install_dependency("markitdown")

def install_optional_dependencies():
    """安装可选依赖（按需）"""
    print("\n安装可选依赖（按需）...")
    
    # 可选依赖安装选项
    optional_packages = [
        ("PDF支持", "pdfminer.six pdfplumber"),
        ("Word支持", "mammoth lxml"),
        ("Excel支持", "pandas openpyxl"),
        ("PowerPoint支持", "python-pptx"),
        ("音频转录", "pydub SpeechRecognition"),
        ("YouTube转录", "youtube-transcript-api"),
    ]
    
    print("\n可选功能:")
    for i, (name, packages) in enumerate(optional_packages, 1):
        print(f"  {i}. {name}: {packages}")
    
    print("\n请输入要安装的功能编号（用逗号分隔，或输入'all'安装全部）:")
    choice = input("选择: ").strip().lower()
    
    if choice == 'all':
        # 安装所有可选依赖
        for name, packages in optional_packages:
            print(f"\n安装{name}...")
            for package in packages.split():
                install_dependency(package)
    elif choice:
        # 安装选中的依赖
        choices = [c.strip() for c in choice.split(',')]
        for choice_str in choices:
            try:
                idx = int(choice_str) - 1
                if 0 <= idx < len(optional_packages):
                    name, packages = optional_packages[idx]
                    print(f"\n安装{name}...")
                    for package in packages.split():
                        install_dependency(package)
                else:
                    print(f"⚠ 无效的选择: {choice_str}")
            except ValueError:
                print(f"⚠ 无效的输入: {choice_str}")
    
    # Azure依赖需要单独处理（有额外配置）
    print("\nAzure Document Intelligence依赖:")
    print("  需要: azure-ai-documentintelligence azure-identity")
    azure_choice = input("是否安装Azure依赖? (y/N): ").strip().lower()
    
    if azure_choice == 'y':
        print("安装Azure依赖...")
        install_dependency("azure-ai-documentintelligence")
        install_dependency("azure-identity")

def create_virtual_environment():
    """创建虚拟环境（可选）"""
    print("\n创建虚拟环境（推荐）...")
    
    venv_name = "markitdown_env"
    
    print(f"将在当前目录创建虚拟环境: {venv_name}")
    create_choice = input("是否创建虚拟环境? (Y/n): ").strip().lower()
    
    if create_choice in ['y', 'yes', '']:
        try:
            # 使用venv创建虚拟环境
            result = subprocess.run(
                [sys.executable, "-m", "venv", venv_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✓ 虚拟环境创建成功: {venv_name}")
                
                # 显示激活命令
                system = platform.system()
                if system == "Windows":
                    activate_cmd = f"{venv_name}\\Scripts\\activate"
                else:
                    activate_cmd = f"source {venv_name}/bin/activate"
                
                print(f"\n激活虚拟环境:")
                print(f"  {activate_cmd}")
                print(f"\n然后在虚拟环境中重新运行此脚本")
                
                return True
            else:
                print(f"✗ 虚拟环境创建失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"✗ 创建虚拟环境时出错: {e}")
            return False
    
    return False

def main():
    """主函数"""
    print("="*60)
    print("MarkItDown转换技能依赖安装工具")
    print("="*60)
    
    # 检查Python版本
    if not check_python_version():
        print("\n请升级Python到3.10或更高版本后再运行此脚本")
        return
    
    # 检查是否在虚拟环境中
    in_venv = sys.prefix != sys.base_prefix
    if not in_venv:
        print("\n⚠ 当前不在虚拟环境中")
        print("建议使用虚拟环境避免依赖冲突")
        
        if create_virtual_environment():
            return  # 虚拟环境创建成功，退出让用户激活
    else:
        print("\n✓ 当前在虚拟环境中")
    
    # 检查现有依赖
    core_installed = check_core_dependencies()
    optional_groups = check_optional_dependencies()
    
    # 安装决策
    if not core_installed:
        print("\n核心依赖不完整，需要安装")
        if not install_core_dependencies():
            print("\n✗ 核心依赖安装失败")
            return
    else:
        print("\n✓ 核心依赖已安装")
    
    # 可选依赖安装
    missing_groups = [name for name, installed in optional_groups.items() if not installed]
    if missing_groups:
        print(f"\n缺少的可选功能: {', '.join(missing_groups)}")
        install_optional = input("是否安装可选依赖? (Y/n): ").strip().lower()
        
        if install_optional in ['y', 'yes', '']:
            install_optional_dependencies()
    else:
        print("\n✓ 所有可选依赖已安装")
    
    # 最终检查
    print("\n" + "="*60)
    print("最终依赖检查...")
    
    final_core = check_core_dependencies()
    final_optional = check_optional_dependencies()
    
    if final_core:
        print("\n✓ 核心依赖检查通过")
        
        # 显示可用的功能
        available_features = []
        for feature, installed in final_optional.items():
            if installed:
                available_features.append(feature)
        
        if available_features:
            print(f"\n可用的高级功能:")
            for feature in available_features:
                print(f"  • {feature}")
        
        print("\n" + "="*60)
        print("安装完成! MarkItDown转换技能已准备好使用")
        print("="*60)
        
        # 使用提示
        print("\n使用提示:")
        print("1. 基本转换: python examples/basic_conversion.py")
        print("2. 高级功能: python examples/advanced_options.py")
        print("3. 查看技能信息: python -c \"from scripts.tool_registry import markitdown_get_info; print(markitdown_get_info())\"")
        
    else:
        print("\n✗ 安装失败，某些依赖仍缺失")
        print("请手动安装: pip install 'markitdown[all]'")

if __name__ == "__main__":
    main()