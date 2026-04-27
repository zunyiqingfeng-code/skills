#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
全局图片配置 - 记住默认图片路径和搜索规则
"""

import os
import json
import sys
from pathlib import Path

class GlobalImageConfig:
    """全局图片配置管理器"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".config" / "vision_analyzer"
        self.global_config_file = self.config_dir / "global_config.json"
        
        # 默认配置
        self.default_config = {
            "default_image_paths": [
                str(Path.home() / "Pictures"),
                str(Path.home() / "Pictures" / "Screenshots"),
                str(Path.home() / "Desktop"),
                str(Path.home() / "Downloads"),
            ],
            "auto_search_by_name": True,  # 根据文件名自动搜索
            "search_recursive": True,     # 递归搜索子目录
            "preferred_extensions": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"],
            "remember_last_path": True,   # 记住上次使用的路径
            "last_used_path": str(Path.home() / "Pictures" / "Screenshots"),
        }
        
        self.config = self.load_config()
    
    def load_config(self):
        """加载全局配置"""
        try:
            if self.global_config_file.exists():
                with open(self.global_config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并默认配置
                    for key, value in self.default_config.items():
                        if key not in config:
                            config[key] = value
                    return config
            else:
                # 创建默认配置
                self.config_dir.mkdir(parents=True, exist_ok=True)
                self.save_config(self.default_config)
                return self.default_config.copy()
        except Exception as e:
            print(f"[GlobalImageConfig] 加载配置失败: {e}")
            return self.default_config.copy()
    
    def save_config(self, config=None):
        """保存全局配置"""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            with open(self.global_config_file, 'w', encoding='utf-8') as f:
                json.dump(config or self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[GlobalImageConfig] 保存配置失败: {e}")
            return False
    
    def find_image_by_name(self, image_name):
        """根据文件名在默认路径中查找图片"""
        if not self.config.get("auto_search_by_name", True):
            return None
        
        search_paths = self.config.get("default_image_paths", [])
        recursive = self.config.get("search_recursive", True)
        extensions = self.config.get("preferred_extensions", [])
        
        # 如果文件名没有扩展名，添加常见扩展名
        base_name = os.path.splitext(image_name)[0]
        if not any(image_name.lower().endswith(ext) for ext in extensions):
            search_names = [base_name + ext for ext in extensions]
        else:
            search_names = [image_name]
        
        print(f"[GlobalImageConfig] 搜索图片: {image_name}")
        print(f"[GlobalImageConfig] 搜索路径: {search_paths}")
        
        for search_path in search_paths:
            if not os.path.exists(search_path):
                continue
            
            for search_name in search_names:
                if recursive:
                    # 递归搜索
                    for root, dirs, files in os.walk(search_path):
                        for file in files:
                            if file.lower() == search_name.lower():
                                found_path = os.path.join(root, file)
                                print(f"[GlobalImageConfig] 找到图片: {found_path}")
                                # 更新最后使用的路径
                                self.update_last_path(os.path.dirname(found_path))
                                return found_path
                else:
                    # 非递归搜索
                    test_path = os.path.join(search_path, search_name)
                    if os.path.exists(test_path):
                        print(f"[GlobalImageConfig] 找到图片: {test_path}")
                        self.update_last_path(search_path)
                        return test_path
        
        print(f"[GlobalImageConfig] 未找到图片: {image_name}")
        return None
    
    def update_last_path(self, path):
        """更新最后使用的路径"""
        if self.config.get("remember_last_path", True):
            self.config["last_used_path"] = str(path)
            self.save_config()
    
    def add_default_path(self, path):
        """添加默认搜索路径"""
        path_str = str(path)
        if path_str not in self.config["default_image_paths"]:
            self.config["default_image_paths"].append(path_str)
            self.save_config()
            return True
        return False
    
    def remove_default_path(self, path):
        """移除默认搜索路径"""
        path_str = str(path)
        if path_str in self.config["default_image_paths"]:
            self.config["default_image_paths"].remove(path_str)
            self.save_config()
            return True
        return False
    
    def set_primary_path(self, path):
        """设置主要搜索路径（放在第一位）"""
        path_str = str(path)
        current_paths = self.config.get("default_image_paths", [])
        
        if path_str in current_paths:
            current_paths.remove(path_str)
        
        current_paths.insert(0, path_str)
        self.config["default_image_paths"] = current_paths
        self.save_config()
        return True
    
    def show_config(self):
        """显示当前配置"""
        print("=" * 60)
        print("全局图片配置")
        print("=" * 60)
        print(f"自动搜索: {'是' if self.config.get('auto_search_by_name') else '否'}")
        print(f"递归搜索: {'是' if self.config.get('search_recursive') else '否'}")
        print(f"记住最后路径: {'是' if self.config.get('remember_last_path') else '否'}")
        print(f"最后使用路径: {self.config.get('last_used_path', '无')}")
        print("\n默认搜索路径:")
        for i, path in enumerate(self.config.get("default_image_paths", []), 1):
            print(f"  {i}. {path}")
        print("=" * 60)

# 全局实例
_global_image_config_instance = None

def get_global_image_config():
    """获取全局配置实例"""
    global _global_image_config_instance
    if _global_image_config_instance is None:
        _global_image_config_instance = GlobalImageConfig()
    return _global_image_config_instance

def find_image(image_name_or_path):
    """智能查找图片"""
    config = get_global_image_config()
    
    # 如果已经是完整路径，直接返回
    if os.path.isabs(image_name_or_path) and os.path.exists(image_name_or_path):
        return image_name_or_path
    
    # 如果是相对路径，尝试在当前目录查找
    if os.path.exists(image_name_or_path):
        return os.path.abspath(image_name_or_path)
    
    # 根据文件名在默认路径中查找
    return config.find_image_by_name(image_name_or_path)

def test_global_config():
    """测试全局配置系统"""
    config = get_global_image_config()
    
    print("当前全局配置:")
    config.show_config()
    
    # 测试查找功能
    print("\n测试图片查找功能...")
    
    # 测试1: 查找已知图片
    test_image = "屏幕截图 2026-04-20 104554.png"
    found = find_image(test_image)
    if found:
        print(f"找到图片: {found}")
    else:
        print(f"未找到图片: {test_image}")
    
    # 测试2: 添加新路径
    print("\n添加桌面到搜索路径...")
    desktop_path = str(Path.home() / "Desktop")
    config.add_default_path(desktop_path)
    
    print("\n更新后的配置:")
    config.show_config()

if __name__ == "__main__":
    test_global_config()