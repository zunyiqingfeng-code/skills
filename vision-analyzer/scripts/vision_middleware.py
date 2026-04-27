#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
视觉中间件 - 方案A的复杂实现
提供自动拦截和图片分析功能
"""

import re
import json
import time
import threading
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path
import sys

# 导入视觉功能
try:
    from .vision_processor import get_vision_processor
    from .vision_helper import analyze_image, get_stats
    VISION_AVAILABLE = True
except ImportError:
    # 尝试从父目录导入
    skill_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(skill_dir))
    try:
        from scripts.vision_processor import get_vision_processor
        from scripts.vision_helper import analyze_image, get_stats
        VISION_AVAILABLE = True
    except ImportError:
        VISION_AVAILABLE = False

@dataclass
class AnalysisResult:
    """分析结果"""
    success: bool
    image_path: str
    image_type: str  # 'file', 'url'
    analysis_text: str
    language: str = 'zh'
    detail_level: str = 'normal'
    processing_time: float = 0.0
    error_message: Optional[str] = None
    timestamp: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """转换为JSON"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

@dataclass  
class MessageAnalysis:
    """消息分析结果"""
    original_message: str
    has_image_references: bool
    image_references: List[Dict[str, Any]]
    analysis_results: List[AnalysisResult]
    should_respond: bool = True
    response_prefix: str = "📸 图片分析结果:"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'original_message': self.original_message,
            'has_image_references': self.has_image_references,
            'image_references': self.image_references,
            'analysis_results': [r.to_dict() for r in self.analysis_results],
            'should_respond': self.should_respond,
            'response_prefix': self.response_prefix
        }

class VisionMiddleware:
    """
    视觉中间件 - 自动拦截和处理图片分析
    
    这个中间件设计为在消息处理流程中插入：
    1. 拦截输入消息
    2. 检测图片引用
    3. 自动分析图片
    4. 修改或增强回复
    5. 提供统计和监控
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化中间件"""
        self.config = config or {}
        self.processor = None
        self.stats = {
            'messages_processed': 0,
            'images_detected': 0,
            'images_analyzed': 0,
            'auto_responses': 0,
            'errors': 0
        }
        
        if VISION_AVAILABLE:
            self.processor = get_vision_processor()
            print("[VisionMiddleware] 视觉功能已启用")
        else:
            print("[VisionMiddleware] 警告: 视觉功能不可用")
    
    def intercept_message(self, message: str, context: Optional[Dict[str, Any]] = None) -> MessageAnalysis:
        """
        拦截并分析消息
        
        Args:
            message: 原始消息文本
            context: 上下文信息（用户ID、会话ID等）
            
        Returns:
            MessageAnalysis: 分析结果
        """
        start_time = time.time()
        self.stats['messages_processed'] += 1
        
        if not self.processor:
            return MessageAnalysis(
                original_message=message,
                has_image_references=False,
                image_references=[],
                analysis_results=[]
            )
        
        # 检测图片引用
        detections = self.processor.detect_image_references(message)
        self.stats['images_detected'] += len(detections)
        
        if not detections:
            return MessageAnalysis(
                original_message=message,
                has_image_references=False,
                image_references=[],
                analysis_results=[]
            )
        
        # 分析检测到的图片
        analysis_results = []
        for detection in detections:
            if detection['type'] in ('file', 'url'):
                result = self._analyze_single_image(detection)
                if result:
                    analysis_results.append(result)
                    self.stats['images_analyzed'] += 1
        
        # 判断是否需要响应
        should_respond = self._should_respond(message, detections, analysis_results)
        
        elapsed = time.time() - start_time
        
        return MessageAnalysis(
            original_message=message,
            has_image_references=len(detections) > 0,
            image_references=detections,
            analysis_results=analysis_results,
            should_respond=should_respond,
            response_prefix=f"🔍 检测到 {len(analysis_results)} 张图片，分析结果:"
        )
    
    def _analyze_single_image(self, detection: Dict[str, Any]) -> Optional[AnalysisResult]:
        """分析单个图片"""
        try:
            start_time = time.time()
            
            path = detection['path']
            lang = detection.get('language_hint', 'zh')
            detail = detection.get('detail_hint', 'normal')
            question = detection.get('question_hint', '请详细描述这张图片的内容')
            
            # 执行分析
            analysis_text = analyze_image(path, question, lang, detail)
            
            elapsed = time.time() - start_time
            
            return AnalysisResult(
                success=True,
                image_path=path,
                image_type=detection['type'],
                analysis_text=analysis_text,
                language=lang,
                detail_level=detail,
                processing_time=elapsed,
                timestamp=time.time()
            )
            
        except Exception as e:
            self.stats['errors'] += 1
            return AnalysisResult(
                success=False,
                image_path=detection.get('path', '未知'),
                image_type=detection.get('type', 'unknown'),
                analysis_text='',
                error_message=str(e),
                timestamp=time.time()
            )
    
    def _should_respond(self, message: str, detections: List[Dict], results: List[AnalysisResult]) -> bool:
        """判断是否需要响应图片分析结果"""
        if not results:
            return False
        
        # 检查是否有成功的分析
        successful_results = [r for r in results if r.success]
        if not successful_results:
            return False
        
        # 检查消息是否明确请求分析
        explicit_patterns = [
            r'分析.*图片', r'描述.*图片', r'识别.*图片',
            r'分析.*图像', r'描述.*图像', r'识别.*图像',
            r'what.*in.*image', r'describe.*image', r'analyze.*image'
        ]
        
        for pattern in explicit_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                self.stats['auto_responses'] += 1
                return True
        
        # 检查是否包含图片路径或URL（自动触发）
        has_path_or_url = any(d['type'] in ('file', 'url') for d in detections)
        if has_path_or_url:
            self.stats['auto_responses'] += 1
            return True
        
        return False
    
    def generate_response(self, analysis: MessageAnalysis) -> str:
        """生成响应文本"""
        if not analysis.should_respond or not analysis.analysis_results:
            return ""
        
        response_parts = [analysis.response_prefix]
        
        for i, result in enumerate(analysis.analysis_results, 1):
            if result.success:
                # 简洁显示路径
                if len(result.image_path) > 50:
                    display_path = f"...{result.image_path[-47:]}"
                else:
                    display_path = result.image_path
                
                response_parts.append(f"\n{i}. {display_path}")
                response_parts.append(result.analysis_text)
            else:
                response_parts.append(f"\n{i}. [分析失败] {result.image_path}")
                response_parts.append(f"   错误: {result.error_message}")
        
        return "\n".join(response_parts)
    
    def process_with_middleware(self, message: str, 
                               original_handler: Callable[[str], str]) -> str:
        """
        使用中间件处理消息
        
        Args:
            message: 原始消息
            original_handler: 原始消息处理器
            
        Returns:
            str: 增强的响应
        """
        # 1. 拦截和分析消息
        analysis = self.intercept_message(message)
        
        # 2. 获取原始响应
        original_response = original_handler(message)
        
        # 3. 生成图片分析响应
        vision_response = self.generate_response(analysis)
        
        # 4. 合并响应
        if vision_response:
            return f"{vision_response}\n\n{original_response}"
        else:
            return original_response
    
    def get_stats_summary(self) -> Dict[str, Any]:
        """获取统计摘要"""
        vision_stats = {}
        if VISION_AVAILABLE:
            try:
                vision_stats = get_stats()
            except Exception:
                vision_stats = {'error': '无法获取视觉统计'}
        
        return {
            'middleware': self.stats.copy(),
            'vision': vision_stats,
            'timestamp': time.time()
        }
    
    def reset_stats(self):
        """重置统计"""
        self.stats = {
            'messages_processed': 0,
            'images_detected': 0,
            'images_analyzed': 0,
            'auto_responses': 0,
            'errors': 0
        }

# 全局中间件实例
_middleware_instance = None

def get_vision_middleware(config: Optional[Dict[str, Any]] = None) -> VisionMiddleware:
    """获取视觉中间件单例"""
    global _middleware_instance
    if _middleware_instance is None:
        _middleware_instance = VisionMiddleware(config)
    return _middleware_instance

def create_middleware_hook(config: Optional[Dict[str, Any]] = None) -> Callable:
    """
    创建中间件钩子函数
    
    返回一个函数，可以插入到消息处理管道中
    """
    middleware = get_vision_middleware(config)
    
    def hook_function(message: str, next_handler: Callable[[str], str]) -> str:
        """中间件钩子"""
        return middleware.process_with_middleware(message, next_handler)
    
    return hook_function

# 示例使用
if __name__ == "__main__":
    print("视觉中间件测试")
    print("=" * 60)
    
    if not VISION_AVAILABLE:
        print("错误: 视觉功能不可用")
        sys.exit(1)
    
    # 创建中间件
    middleware = VisionMiddleware()
    
    # 测试消息
    test_messages = [
        "请分析这个截图: C:\\Users\\曾金昌\\Pictures\\Screenshots\\4dc7dab7-349b-4302-91b6-a55d8c8d0b4c.png",
        "看看这个图片 https://example.com/test.jpg",
        "用英文描述这张图片",
        "这是什么图表？",
        "普通文本消息"
    ]
    
    # 模拟原始处理器
    def mock_handler(message: str) -> str:
        return f"原始响应: 已处理消息 '{message[:20]}...'"
    
    for msg in test_messages:
        print(f"\n测试消息: {msg}")
        
        # 使用中间件处理
        enhanced_response = middleware.process_with_middleware(msg, mock_handler)
        
        # 显示结果
        print(f"增强响应:\n{enhanced_response}")
    
    # 显示统计
    print("\n" + "=" * 60)
    print("中间件统计:")
    stats = middleware.get_stats_summary()
    print(json.dumps(stats, indent=2, ensure_ascii=False))