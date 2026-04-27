#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
论文分析模块 - 分析学术论文的结构、方法和贡献
"""

import re
from typing import Dict, List, Optional

def analyze_paper(content: str) -> Dict[str, any]:
    """
    分析论文内容，提取关键信息
    
    参数:
        content: 论文文本内容
    
    返回:
        包含论文分析结果的字典
    """
    analysis = {
        'title': extract_title(content),
        'abstract': extract_abstract(content),
        'keywords': extract_keywords(content),
        'sections': extract_sections(content),
        'methods': extract_methods(content),
        'contributions': extract_contributions(content),
        'limitations': extract_limitations(content)
    }
    
    return analysis

def extract_title(content: str) -> str:
    """提取论文标题"""
    lines = content.split('\n')
    for line in lines[:10]:  # 标题通常在前10行
        if line.strip() and len(line.strip()) > 5:
            return line.strip()
    return "未找到标题"

def extract_abstract(content: str) -> str:
    """提取摘要"""
    abstract_match = re.search(r'摘要[：:](.*?)(?=\n关键词|$)', content, re.DOTALL)
    if abstract_match:
        return abstract_match.group(1).strip()
    return "未找到摘要"

def extract_keywords(content: str) -> List[str]:
    """提取关键词"""
    keywords_match = re.search(r'关键词[：:](.*?)(?=\n|$)', content)
    if keywords_match:
        keywords_str = keywords_match.group(1)
        # 分割关键词
        keywords = re.split(r'[;；,，、]', keywords_str)
        return [k.strip() for k in keywords if k.strip()]
    return []

def extract_sections(content: str) -> Dict[str, str]:
    """提取论文各章节"""
    sections = {}
    section_pattern = r'([一二三四五六七八九十0-9]+[\.、．])\s*(.*?)'
    
    current_section = None
    current_content = []
    
    for line in content.split('\n'):
        match = re.match(section_pattern, line)
        if match:
            if current_section:
                sections[current_section] = '\n'.join(current_content)
            current_section = match.group(2).strip()
            current_content = []
        elif current_section:
            current_content.append(line)
    
    if current_section:
        sections[current_section] = '\n'.join(current_content)
    
    return sections

def extract_methods(content: str) -> List[str]:
    """提取研究方法"""
    methods = []
    
    # 常见研究方法关键词
    method_keywords = [
        '实验', '调查', '访谈', '观察', '文献', '统计', 
        '分析', '建模', '仿真', '测试', '验证'
    ]
    
    for keyword in method_keywords:
        if keyword in content:
            methods.append(f"{keyword}法")
    
    return methods

def extract_contributions(content: str) -> List[str]:
    """提取主要贡献"""
    contributions = []
    
    # 寻找贡献相关段落
    contribution_patterns = [
        r'主要贡献[：:](.*?)(?=\n|$)',
        r'创新点[：:](.*?)(?=\n|$)',
        r'本文[：:](.*?)(?=\n|$)'
    ]
    
    for pattern in contribution_patterns:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            contribution_text = match.group(1).strip()
            # 分割成多个贡献点
            points = re.split(r'[0-9]+[\.、．]', contribution_text)
            contributions.extend([p.strip() for p in points if p.strip()])
    
    return contributions[:5]  # 返回前5个贡献

def extract_limitations(content: str) -> List[str]:
    """提取研究局限"""
    limitations = []
    
    # 寻找局限相关段落
    limitation_patterns = [
        r'局限[性点][：:](.*?)(?=\n|$)',
        r'不足[之处][：:](.*?)(?=\n|$)',
        r'未来[工作展望][：:](.*?)(?=\n|$)'
    ]
    
    for pattern in limitation_patterns:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            limitation_text = match.group(1).strip()
            limitations.append(limitation_text)
    
    return limitations

def extract_key_points(content: str) -> Dict[str, any]:
    """
    提取论文关键点
    
    参数:
        content: 论文文本内容
    
    返回:
        包含关键点的字典
    """
    analysis = analyze_paper(content)
    
    key_points = {
        '核心观点': analysis['contributions'][:3],
        '研究方法': analysis['methods'],
        '主要结论': extract_conclusions(content),
        '创新点': analysis['contributions'],
        '应用价值': extract_application_value(content)
    }
    
    return key_points

def extract_conclusions(content: str) -> List[str]:
    """提取结论"""
    conclusions = []
    
    # 寻找结论段落
    conclusion_match = re.search(r'结论[：:](.*?)(?=\n参考文献|$)', content, re.DOTALL)
    if conclusion_match:
        conclusion_text = conclusion_match.group(1).strip()
        # 分割成多个结论点
        points = re.split(r'[0-9]+[\.、．]', conclusion_text)
        conclusions.extend([p.strip() for p in points if p.strip()])
    
    return conclusions

def extract_application_value(content: str) -> str:
    """提取应用价值"""
    value_patterns = [
        r'应用价值[：:](.*?)(?=\n|$)',
        r'实际应用[：:](.*?)(?=\n|$)',
        r'工程应用[：:](.*?)(?=\n|$)'
    ]
    
    for pattern in value_patterns:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            return match.group(1).strip()
    
    return "未明确说明应用价值"
