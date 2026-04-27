#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OpenCode记忆系统 - 记录和记忆OpenCode的功能和能力
"""

import os
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

class OpenCodeMemory:
    """OpenCode记忆管理器"""
    
    def __init__(self):
        self.memory_dir = Path.home() / ".opencode_memory"
        self.memory_file = self.memory_dir / "memory.json"
        self.memory = self.load_memory()
        
    def load_memory(self) -> Dict[str, Any]:
        """加载记忆"""
        try:
            if self.memory_file.exists():
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # 创建初始记忆
                initial_memory = {
                    "created_at": datetime.now().isoformat(),
                    "last_updated": datetime.now().isoformat(),
                    "version": "1.0",
                    "capabilities": {},
                    "skills": {},
                    "configurations": {},
                    "user_preferences": {},
                    "analysis_history": [],
                    "important_notes": []
                }
                self.memory_dir.mkdir(parents=True, exist_ok=True)
                self.save_memory(initial_memory)
                return initial_memory
        except Exception as e:
            print(f"[OpenCodeMemory] 加载记忆失败: {e}")
            return {}
    
    def save_memory(self, memory: Optional[Dict[str, Any]] = None):
        """保存记忆"""
        try:
            self.memory_dir.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory or self.memory, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[OpenCodeMemory] 保存记忆失败: {e}")
            return False
    
    def update_memory(self, updates: Dict[str, Any]):
        """更新记忆"""
        self.memory.update(updates)
        self.memory["last_updated"] = datetime.now().isoformat()
        return self.save_memory()
    
    # ===== 能力记录 =====
    
    def record_capability(self, name: str, description: str, status: str = "active"):
        """记录能力"""
        if "capabilities" not in self.memory:
            self.memory["capabilities"] = {}
        
        self.memory["capabilities"][name] = {
            "description": description,
            "status": status,
            "recorded_at": datetime.now().isoformat(),
            "last_used": datetime.now().isoformat()
        }
        return self.update_memory({"capabilities": self.memory["capabilities"]})
    
    def update_capability_usage(self, name: str):
        """更新能力使用时间"""
        if "capabilities" in self.memory and name in self.memory["capabilities"]:
            self.memory["capabilities"][name]["last_used"] = datetime.now().isoformat()
            return self.update_memory({"capabilities": self.memory["capabilities"]})
        return False
    
    # ===== 技能记录 =====
    
    def record_skill(self, skill_name: str, skill_info: Dict[str, Any]):
        """记录技能"""
        if "skills" not in self.memory:
            self.memory["skills"] = {}
        
        skill_info["recorded_at"] = datetime.now().isoformat()
        skill_info["last_used"] = datetime.now().isoformat()
        
        self.memory["skills"][skill_name] = skill_info
        return self.update_memory({"skills": self.memory["skills"]})
    
    # ===== 配置记录 =====
    
    def record_configuration(self, config_name: str, config_details: Dict[str, Any]):
        """记录配置"""
        if "configurations" not in self.memory:
            self.memory["configurations"] = {}
        
        config_details["configured_at"] = datetime.now().isoformat()
        config_details["last_modified"] = datetime.now().isoformat()
        
        self.memory["configurations"][config_name] = config_details
        return self.update_memory({"configurations": self.memory["configurations"]})
    
    # ===== 分析历史 =====
    
    def record_analysis(self, image_path: str, analysis_type: str, result_summary: str):
        """记录分析历史"""
        if "analysis_history" not in self.memory:
            self.memory["analysis_history"] = []
        
        analysis_record = {
            "timestamp": datetime.now().isoformat(),
            "image_path": image_path,
            "image_name": os.path.basename(image_path),
            "analysis_type": analysis_type,
            "result_summary": result_summary[:500]  # 限制长度
        }
        
        # 保持最近100条记录
        self.memory["analysis_history"].insert(0, analysis_record)
        if len(self.memory["analysis_history"]) > 100:
            self.memory["analysis_history"] = self.memory["analysis_history"][:100]
        
        return self.update_memory({"analysis_history": self.memory["analysis_history"]})
    
    # ===== 重要笔记 =====
    
    def add_important_note(self, note: str, category: str = "general"):
        """添加重要笔记"""
        if "important_notes" not in self.memory:
            self.memory["important_notes"] = []
        
        note_record = {
            "timestamp": datetime.now().isoformat(),
            "note": note,
            "category": category
        }
        
        self.memory["important_notes"].append(note_record)
        return self.update_memory({"important_notes": self.memory["important_notes"]})
    
    # ===== 用户偏好 =====
    
    def record_user_preference(self, preference_name: str, value: Any):
        """记录用户偏好"""
        if "user_preferences" not in self.memory:
            self.memory["user_preferences"] = {}
        
        self.memory["user_preferences"][preference_name] = {
            "value": value,
            "recorded_at": datetime.now().isoformat()
        }
        return self.update_memory({"user_preferences": self.memory["user_preferences"]})
    
    # ===== 查询功能 =====
    
    def get_capabilities(self) -> Dict[str, Any]:
        """获取所有能力"""
        return self.memory.get("capabilities", {})
    
    def get_skills(self) -> Dict[str, Any]:
        """获取所有技能"""
        return self.memory.get("skills", {})
    
    def get_configurations(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self.memory.get("configurations", {})
    
    def get_recent_analyses(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近的分析"""
        history = self.memory.get("analysis_history", [])
        return history[:limit]
    
    def get_important_notes(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取重要笔记"""
        notes = self.memory.get("important_notes", [])
        if category:
            return [note for note in notes if note.get("category") == category]
        return notes
    
    # ===== 摘要功能 =====
    
    def generate_summary(self) -> str:
        """生成记忆摘要"""
        summary_lines = []
        
        # 基本信息
        summary_lines.append("📚 OpenCode记忆摘要")
        summary_lines.append("=" * 60)
        summary_lines.append(f"创建时间: {self.memory.get('created_at', '未知')}")
        summary_lines.append(f"最后更新: {self.memory.get('last_updated', '未知')}")
        summary_lines.append(f"版本: {self.memory.get('version', '1.0')}")
        summary_lines.append("")
        
        # 能力统计
        capabilities = self.get_capabilities()
        if capabilities:
            summary_lines.append("🔧 已记录的能力:")
            for name, info in capabilities.items():
                status = info.get('status', 'unknown')
                desc = info.get('description', '无描述')
                summary_lines.append(f"  • {name} [{status}]: {desc}")
            summary_lines.append("")
        
        # 技能统计
        skills = self.get_skills()
        if skills:
            summary_lines.append("🎯 已记录的技能:")
            for name, info in skills.items():
                desc = info.get('description', info.get('purpose', '无描述'))
                summary_lines.append(f"  • {name}: {desc}")
            summary_lines.append("")
        
        # 配置统计
        configs = self.get_configurations()
        if configs:
            summary_lines.append("⚙️ 已记录的配置:")
            for name, info in configs.items():
                summary_lines.append(f"  • {name}: 配置于 {info.get('configured_at', '未知时间')}")
            summary_lines.append("")
        
        # 最近分析
        recent_analyses = self.get_recent_analyses(5)
        if recent_analyses:
            summary_lines.append("📊 最近分析记录:")
            for i, analysis in enumerate(recent_analyses, 1):
                img_name = analysis.get('image_name', '未知图片')
                analysis_type = analysis.get('analysis_type', '未知类型')
                timestamp = analysis.get('timestamp', '未知时间')
                # 简化时间显示
                if 'T' in timestamp:
                    timestamp = timestamp.split('T')[0]
                summary_lines.append(f"  {i}. {img_name} ({analysis_type}) - {timestamp}")
            summary_lines.append("")
        
        # 重要笔记
        important_notes = self.get_important_notes()
        if important_notes:
            summary_lines.append("💡 重要笔记:")
            for note in important_notes[-3:]:  # 最近3条
                note_text = note.get('note', '')
                category = note.get('category', 'general')
                summary_lines.append(f"  • [{category}] {note_text}")
        
        return '\n'.join(summary_lines)

# 全局实例
_opencode_memory_instance = None

def get_opencode_memory():
    """获取OpenCode记忆实例"""
    global _opencode_memory_instance
    if _opencode_memory_instance is None:
        _opencode_memory_instance = OpenCodeMemory()
    return _opencode_memory_instance

def initialize_opencode_memory():
    """初始化OpenCode记忆"""
    memory = get_opencode_memory()
    
    # 记录当前会话的重要信息
    memory.add_important_note("用户要求记住OpenCode的功能和能力", "system_instruction")
    
    # 记录视觉分析能力
    memory.record_capability(
        name="vision_analysis",
        description="视觉分析能力 - 分析图片内容、提取文字、识别图案",
        status="active"
    )
    
    memory.record_capability(
        name="text_extraction",
        description="文字提取能力 - 使用OCR和离线分析提取图片中的文字",
        status="active"
    )
    
    memory.record_capability(
        name="auto_image_finding",
        description="自动图片查找 - 基于文件名在默认路径中自动查找图片",
        status="active"
    )
    
    # 记录配置
    memory.record_configuration(
        config_name="vision_system",
        config_details={
            "location": r"C:\Users\曾金昌\.claude\skills\vision-analyzer",
            "components": [
                "vision_helper.py - 主分析器",
                "final_text_analyzer.py - 文字分析器",
                "offline_text_analyzer.py - 离线分析器",
                "vision_config.py - 配置管理器",
                "global_image_config.py - 图片查找"
            ],
            "features": [
                "总是分析文字内容",
                "智能方法选择（OCR优先，离线备用）",
                "自动图片查找",
                "详细技术报告"
            ]
        }
    )
    
    # 记录用户偏好
    memory.record_user_preference("always_analyze_text", True)
    memory.record_user_preference("prefer_chinese_output", True)
    memory.record_user_preference("auto_find_images", True)
    
    print("✅ OpenCode记忆系统已初始化")
    return memory

def test_memory_system():
    """测试记忆系统"""
    print("🧪 测试OpenCode记忆系统")
    print("=" * 60)
    
    memory = initialize_opencode_memory()
    
    # 记录一些测试分析
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-19 104131.png",
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-15 012300.png",
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            memory.record_analysis(
                image_path=img_path,
                analysis_type="vision_analysis",
                result_summary=f"分析了 {os.path.basename(img_path)} - Windows文件管理器界面"
            )
    
    # 显示摘要
    summary = memory.generate_summary()
    print(summary)
    
    # 显示记忆文件位置
    print(f"\n📁 记忆文件位置: {memory.memory_file}")
    
    return memory

if __name__ == "__main__":
    test_memory_system()