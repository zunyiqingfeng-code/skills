#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
视觉处理器 - 自动检测和分析图片
集成到OpenCode技能系统中
"""

import re
import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import urllib.parse

# 添加技能脚本目录到路径
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

# 导入vision_helper
try:
    from scripts.vision_helper import (
        analyze_image, analyze_image_zh, analyze_image_en, 
        analyze_image_ja, analyze_image_ko, tool_view_image,
        get_stats, test_connection
    )
    VISION_AVAILABLE = True
except ImportError as e:
    VISION_AVAILABLE = False
    print(f"[WARNING] 视觉功能不可用: {e}")

# 图片扩展名模式
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.tiff', '.tif'}
IMAGE_EXT_PATTERN = r'\.(png|jpg|jpeg|gif|webp|bmp|tiff|tif)(?:\?.*)?$'

# URL模式
URL_PATTERN = r'https?://[^\s<>"\']+\.(png|jpg|jpeg|gif|webp|bmp|tiff|tif)(?:\?[^\s<>"\']*)?'

# 关键词模式
IMAGE_KEYWORDS = [
    r'图片', r'图像', r'截图', r'照片', r'图标', r'图表',
    r'分析图片', r'描述图片', r'识别图片', r'图片内容',
    r'图像分析', r'看图说话', r'图片描述',
    r'image', r'picture', r'photo', r'screenshot', r'chart', r'graph', r'diagram',
    r'analyze image', r'describe image', r"what's in this image",
    r'visual', r'vision'
]

class VisionProcessor:
    """视觉处理器 - 自动检测和处理图片分析"""
    
    def __init__(self):
        self.stats = {
            "total_detected": 0,
            "total_analyzed": 0,
            "auto_triggers": 0,
            "manual_triggers": 0
        }
        
    def detect_image_references(self, text: str) -> List[Dict[str, Any]]:
        """
        检测文本中的图片引用
        
        返回:
            List[Dict]: 每个检测到的图片信息
                - type: 'file' 或 'url'
                - path: 文件路径或URL
                - context: 上下文信息
                - language_hint: 语言提示
                - detail_hint: 详细程度提示
                - normalized_path: 规范化后的路径
                - exists: 文件是否存在
                - error: 错误信息（如果有）
        """
        if not text:
            return []
        
        results = []
        text_lower = text.lower()
        
        # 1. 检测文件路径
        file_patterns = [
            # Windows路径 (C:\path\to\image.png)
            r'[A-Za-z]:[\\/][^\s<>"\']+\.(png|jpg|jpeg|gif|webp|bmp|tiff|tif)',
            # Unix路径 (/path/to/image.png 或 ~/path/to/image.png)
            r'(?:~|/)[^\s<>"\']+\.(png|jpg|jpeg|gif|webp|bmp|tiff|tif)',
            # 相对路径 (./image.png 或 ../image.png)
            r'(?:\.\.?/)[^\s<>"\']+\.(png|jpg|jpeg|gif|webp|bmp|tiff|tif)',
        ]
        
        for pattern in file_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                path = match.group(0)
                # 验证路径是否存在（如果是本地文件）
                if re.match(r'[A-Za-z]:[\\/]', path) or path.startswith('/') or path.startswith('~'):
                    # 规范化路径
                    try:
                        normalized = Path(path).expanduser().resolve()
                        exists = normalized.exists() and normalized.is_file()
                        
                        result = {
                            'type': 'file',
                            'path': path,
                            'normalized_path': str(normalized),
                            'exists': exists,
                            'context': self._extract_context(text, match.start(), match.end()),
                            'language_hint': self._detect_language(text),
                            'detail_hint': self._detect_detail_level(text)
                        }
                        
                        if not exists:
                            result['error'] = f'文件不存在: {str(normalized)}'
                        
                        results.append(result)
                    except Exception as e:
                        # 路径解析失败，但仍可能是一个有效的引用
                        results.append({
                            'type': 'file',
                            'path': path,
                            'normalized_path': path,
                            'exists': False,
                            'context': self._extract_context(text, match.start(), match.end()),
                            'language_hint': self._detect_language(text),
                            'detail_hint': self._detect_detail_level(text),
                            'error': f'路径解析失败: {str(e)}'
                        })
                else:
                    # 相对路径，尝试从当前工作目录解析
                    try:
                        normalized = Path(path).resolve()
                        exists = normalized.exists() and normalized.is_file()
                        
                        result = {
                            'type': 'file',
                            'path': path,
                            'normalized_path': str(normalized),
                            'exists': exists,
                            'context': self._extract_context(text, match.start(), match.end()),
                            'language_hint': self._detect_language(text),
                            'detail_hint': self._detect_detail_level(text)
                        }
                        
                        if not exists:
                            result['error'] = f'文件不存在: {str(normalized)} (从当前目录: {os.getcwd()})'
                        
                        results.append(result)
                    except Exception as e:
                        results.append({
                            'type': 'file',
                            'path': path,
                            'normalized_path': path,
                            'exists': False,
                            'context': self._extract_context(text, match.start(), match.end()),
                            'language_hint': self._detect_language(text),
                            'detail_hint': self._detect_detail_level(text),
                            'error': f'路径解析失败: {str(e)}'
                        })
        
        # 2. 检测URL
        for match in re.finditer(URL_PATTERN, text, re.IGNORECASE):
            url = match.group(0)
            results.append({
                'type': 'url',
                'path': url,
                'normalized_path': url,
                'exists': True,  # URL无法验证存在性，假设有效
                'context': self._extract_context(text, match.start(), match.end()),
                'language_hint': self._detect_language(text),
                'detail_hint': self._detect_detail_level(text)
            })
        
        # 3. 检测明确的图片分析请求（即使没有路径）
        if self._is_explicit_image_request(text):
            results.append({
                'type': 'request',
                'context': text,
                'language_hint': self._detect_language(text),
                'detail_hint': self._detect_detail_level(text),
                'question_hint': self._extract_question(text),
                'error': '未提供图片路径，请提供图片文件路径或URL'
            })
        
        self.stats["total_detected"] += len(results)
        return results
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """提取匹配项周围的上下文"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end]
    
    def _detect_language(self, text: str) -> str:
        """检测文本语言偏好"""
        # 简单的语言检测
        if re.search(r'用中文|中文|汉语', text):
            return 'zh'
        elif re.search(r'用英文|英文|English|in English', text, re.IGNORECASE):
            return 'en'
        elif re.search(r'用日文|日文|日本語|in Japanese', text, re.IGNORECASE):
            return 'ja'
        elif re.search(r'用韩文|韩文|한국어|in Korean', text, re.IGNORECASE):
            return 'ko'
        elif re.search(r'用法文|法文|français|in French', text, re.IGNORECASE):
            return 'fr'
        elif re.search(r'用西班牙文|西班牙文|español|in Spanish', text, re.IGNORECASE):
            return 'es'
        elif re.search(r'用德文|德文|Deutsch|in German', text, re.IGNORECASE):
            return 'de'
        
        # 默认根据文本特征判断
        if re.search(r'[一-龥]', text):  # 包含中文字符
            return 'zh'
        else:
            return 'en'  # 默认英文
    
    def _detect_detail_level(self, text: str) -> str:
        """检测详细程度偏好"""
        if re.search(r'简要|简单|概要|brief|simple|summary', text, re.IGNORECASE):
            return 'brief'
        elif re.search(r'详细|仔细|全面|详细描述|detailed|comprehensive|thorough', text, re.IGNORECASE):
            return 'detailed'
        elif re.search(r'全面|完整|完整分析|comprehensive|complete', text, re.IGNORECASE):
            return 'comprehensive'
        else:
            return 'normal'
    
    def _is_explicit_image_request(self, text: str) -> bool:
        """检查是否是明确的图片分析请求"""
        request_patterns = [
            r'分析.*图片',
            r'描述.*图片',
            r'识别.*图片',
            r'图片.*内容',
            r'图像.*分析',
            r'看图说话',
            r'analyze.*image',
            r'describe.*image',
            r'what.*in.*image',
            r'识别.*图像',
            r'图片.*描述'
        ]
        
        for pattern in request_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        # 检查关键词
        for keyword in IMAGE_KEYWORDS:
            if re.search(rf'\b{re.escape(keyword)}\b', text, re.IGNORECASE):
                return True
        
        return False
    
    def _extract_question(self, text: str) -> Optional[str]:
        """从请求中提取具体问题"""
        questions = {
            '文字': '图片中有哪些文字？',
            '颜色': '图片的主要颜色是什么？',
            '物体': '图片中有哪些物体？',
            '场景': '描述图片中的场景',
            '人物': '图片中有哪些人物？他们在做什么？',
            '图表': '这是什么类型的图表？它表示什么数据？',
            '截图': '这个截图显示什么内容？',
            '照片': '描述这张照片的内容'
        }
        
        for key, question in questions.items():
            if key in text:
                return question
        
        return None
    
    def analyze_detected_images(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """分析检测到的图片"""
        if not VISION_AVAILABLE:
            return [{
                'error': '视觉功能不可用，请确保已安装依赖：pip install openai httpx pillow'
            }]
        
        results = []
        for detection in detections:
            try:
                if detection['type'] in ('file', 'url'):
                    # 提取分析参数
                    path = detection['path']
                    lang = detection.get('language_hint', 'zh')
                    detail = detection.get('detail_hint', 'normal')
                    question = detection.get('question_hint', '请详细描述这张图片的内容')
                    
                    # 执行分析
                    result = analyze_image(path, question, lang, detail)
                    
                    results.append({
                        'type': detection['type'],
                        'path': path,
                        'language': lang,
                        'detail_level': detail,
                        'result': result,
                        'success': True
                    })
                    
                    self.stats["total_analyzed"] += 1
                    if detection.get('context', ''):
                        self.stats["auto_triggers"] += 1
                    else:
                        self.stats["manual_triggers"] += 1
                        
                elif detection['type'] == 'request':
                    # 没有具体图片的请求
                    results.append({
                        'type': 'request',
                        'result': '我注意到您想分析图片，请提供图片路径或URL。',
                        'success': True
                    })
                    
            except Exception as e:
                results.append({
                    'type': detection.get('type', 'unknown'),
                    'path': detection.get('path', ''),
                    'error': str(e),
                    'success': False
                })
        
        return results
    
    def format_analysis_results(self, analyses: List[Dict[str, Any]]) -> str:
        """格式化分析结果用于输出"""
        if not analyses:
            return ""
        
        formatted = []
        
        for i, analysis in enumerate(analyses):
            if not analysis.get('success', False):
                error = analysis.get('error', '未知错误')
                formatted.append(f"[图片分析失败] {error}")
                continue
            
            if analysis.get('type') == 'request':
                formatted.append(analysis.get('result', ''))
                continue
            
            # 标准图片分析结果
            result = analysis.get('result', '')
            path = analysis.get('path', '未知路径')
            
            # 简洁显示长路径
            if len(path) > 50:
                display_path = f"...{path[-47:]}"
            else:
                display_path = path
            
            formatted.append(f"📸 图片分析: {display_path}\n{result}")
        
        return "\n\n".join(formatted)
    
    def process_message(self, message: str, is_user_message: bool = True) -> Tuple[str, bool]:
        """
        处理消息，自动检测并分析图片
        
        返回:
            Tuple[str, bool]: (分析结果, 是否执行了分析)
        """
        if not is_user_message:
            return "", False
        
        # 检测图片引用
        detections = self.detect_image_references(message)
        if not detections:
            return "", False
        
        # 分析检测到的图片
        analyses = self.analyze_detected_images(detections)
        
        # 格式化结果
        result_text = self.format_analysis_results(analyses)
        
        return result_text, len(analyses) > 0
    
    def get_processor_stats(self) -> Dict[str, Any]:
        """获取处理器统计信息"""
        vision_stats = {}
        if VISION_AVAILABLE:
            try:
                vision_stats = get_stats()
            except Exception:
                vision_stats = {'error': '无法获取视觉统计'}
        
        return {
            'processor': self.stats.copy(),
            'vision': vision_stats
        }


# 单例实例
_processor_instance = None

def get_vision_processor() -> VisionProcessor:
    """获取视觉处理器单例"""
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = VisionProcessor()
    return _processor_instance


def test_processor():
    """测试处理器"""
    processor = VisionProcessor()
    
    test_messages = [
        "请分析这个图片: C:\\Users\\曾金昌\\Pictures\\Screenshots\\test.png",
        "看看这个截图 https://example.com/image.jpg",
        "描述一下这张图片的内容",
        "用英文分析这张图片",
        "这个图表显示什么？"
    ]
    
    for msg in test_messages:
        print(f"\n{'='*60}")
        print(f"测试消息: {msg}")
        print(f"{'='*60}")
        
        detections = processor.detect_image_references(msg)
        print(f"检测到 {len(detections)} 个图片引用")
        
        for det in detections:
            print(f"  类型: {det.get('type')}, 路径: {det.get('path', 'N/A')}")
        
        if detections:
            results = processor.analyze_detected_images(detections)
            print(f"分析结果: {len(results)} 个")
            for res in results:
                if res.get('success'):
                    print(f"  成功: {res.get('result', '')[:100]}...")
                else:
                    print(f"  失败: {res.get('error', '未知错误')}")


if __name__ == "__main__":
    # 运行测试
    print("视觉处理器测试")
    print(f"视觉功能可用: {VISION_AVAILABLE}")
    
    if VISION_AVAILABLE:
        # 测试API连接
        print("\nAPI连接测试:")
        print(test_connection())
        
        # 测试处理器
        test_processor()
    else:
        print("\n错误: 视觉功能不可用")
        print("请确保已安装依赖: pip install openai httpx pillow")
        print(f"技能目录: {skill_dir}")