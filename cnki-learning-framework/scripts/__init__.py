#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
中国知网学习框架 - 初始化模块
"""

from .paper_analyzer import analyze_paper, extract_key_points
from .literature_manager import LiteratureManager
from .research_helper import suggest_method, design_experiment

__all__ = [
    'analyze_paper',
    'extract_key_points',
    'LiteratureManager',
    'suggest_method',
    'design_experiment'
]
