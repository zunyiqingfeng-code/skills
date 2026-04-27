#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Vision Analyzer 配置文件
控制是否默认使用 Gemma 进行本地分析
"""

import os
import json
from pathlib import Path

class VisionConfig:
    """视觉分析配置管理器"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".config" / "vision_analyzer"
        self.config_file = self.config_dir / "config.json"
        self.default_config = {
            "use_gemma_by_default": True,  # 默认使用 Gemma
            "prefer_local_over_api": False,  # 优先使用本地分析（即使API可用）
            "cache_models": True,  # 缓存模型
            "language": "auto",  # 自动检测语言
            "detail_level": "comprehensive",  # 默认详细程度 - 调到最高
            "timeout": 30,  # 超时时间（秒）
            "max_image_size_mb": 10,  # 最大图片大小
            "extract_text": True,  # 总是提取文字内容
            "ocr_language": "chi_sim+eng",  # 中英文OCR
        }
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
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
            print(f"[VisionConfig] 加载配置失败: {e}")
            return self.default_config.copy()
    
    def save_config(self, config=None):
        """保存配置文件"""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config or self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[VisionConfig] 保存配置失败: {e}")
            return False
    
    def get(self, key, default=None):
        """获取配置值"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """设置配置值"""
        self.config[key] = value
        return self.save_config()
    
    def update(self, updates):
        """批量更新配置"""
        self.config.update(updates)
        return self.save_config()
    
    def reset_to_defaults(self):
        """重置为默认配置"""
        self.config = self.default_config.copy()
        return self.save_config()
    
    def show_config(self):
        """显示当前配置"""
        print("=" * 50)
        print("Vision Analyzer 配置")
        print("=" * 50)
        for key, value in self.config.items():
            print(f"{key:25}: {value}")
        print("=" * 50)
    
    def enable_gemma(self):
        """启用 Gemma"""
        return self.set("use_gemma_by_default", True)
    
    def disable_gemma(self):
        """禁用 Gemma"""
        return self.set("use_gemma_by_default", False)
    
    def enable_local_priority(self):
        """启用本地优先"""
        return self.set("prefer_local_over_api", True)
    
    def disable_local_priority(self):
        """禁用本地优先"""
        return self.set("prefer_local_over_api", False)

# 全局配置实例
_config_instance = None

def get_vision_config():
    """获取配置实例"""
    global _config_instance
    if _config_instance is None:
        _config_instance = VisionConfig()
    return _config_instance

def test_config():
    """测试配置系统"""
    config = get_vision_config()
    
    print("当前配置:")
    config.show_config()
    
    # 测试修改配置
    print("\n测试修改配置...")
    config.enable_gemma()
    config.enable_local_priority()
    
    print("\n修改后的配置:")
    config.show_config()
    
    # 重置配置
    print("\n重置配置...")
    config.reset_to_defaults()
    
    print("\n重置后的配置:")
    config.show_config()

if __name__ == "__main__":
    test_config()