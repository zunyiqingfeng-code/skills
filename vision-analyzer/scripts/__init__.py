# 视觉分析技能脚本包
"""
vision-analyzer 技能的脚本模块
提供自动图片检测和分析功能
"""

from .vision_helper import (
    analyze_image, analyze_image_zh, analyze_image_en,
    analyze_image_ja, analyze_image_ko, tool_view_image,
    get_stats, test_connection, clear_cache
)

from .vision_processor import (
    VisionProcessor, get_vision_processor
)

__all__ = [
    # vision_helper 导出
    'analyze_image',
    'analyze_image_zh',
    'analyze_image_en',
    'analyze_image_ja',
    'analyze_image_ko',
    'tool_view_image',
    'get_stats',
    'test_connection',
    'clear_cache',
    
    # vision_processor 导出
    'VisionProcessor',
    'get_vision_processor',
]

__version__ = '1.0.0'
__author__ = 'OpenCode Vision Integration'