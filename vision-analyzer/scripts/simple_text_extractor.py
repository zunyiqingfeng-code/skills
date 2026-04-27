#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简单文字提取器 - 不依赖外部模型下载
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional
import traceback

try:
    from PIL import Image, ImageEnhance, ImageFilter
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("警告: PIL/Pillow 未安装")

class SimpleTextExtractor:
    """简单文字提取器 - 基于图像特征分析"""
    
    def __init__(self):
        self.ocr_available = False
        
    def check_ocr(self) -> bool:
        """检查OCR是否可用"""
        if self.ocr_available:
            return True
            
        # 尝试导入easyocr
        try:
            import easyocr
            self.ocr_available = True
            print("[SimpleTextExtractor] OCR可用")
            return True
        except Exception as e:
            print(f"[SimpleTextExtractor] OCR不可用: {e}")
            return False
    
    def analyze_text_features(self, image_path: str) -> Dict[str, Any]:
        """分析图像中的文字特征"""
        if not HAS_PIL:
            return {"has_text": False, "reason": "PIL不可用"}
            
        try:
            img = Image.open(image_path)
            
            # 转换为灰度
            if img.mode != 'L':
                gray_img = img.convert('L')
            else:
                gray_img = img
            
            # 计算边缘特征
            edges = gray_img.filter(ImageFilter.FIND_EDGES)
            
            # 计算直方图
            hist = gray_img.histogram()
            
            # 计算对比度
            enhancer = ImageEnhance.Contrast(gray_img)
            high_contrast = enhancer.enhance(2.0)
            
            # 分析特征
            import numpy as np
            gray_array = np.array(gray_img)
            edges_array = np.array(edges)
            
            # 计算边缘密度
            edge_density = (edges_array > 50).sum() / edges_array.size
            
            # 计算灰度方差
            gray_variance = gray_array.var()
            
            # 计算直方图峰值
            hist_peak = max(hist)
            hist_peak_pos = hist.index(hist_peak)
            
            # 判断是否有文字的特征
            has_text = False
            text_confidence = 0.0
            reasons = []
            
            # 特征1: 高边缘密度（文字通常有清晰边缘）
            if edge_density > 0.05:
                has_text = True
                text_confidence += 0.3
                reasons.append(f"高边缘密度 ({edge_density:.2%})")
            
            # 特征2: 中等灰度方差（文字区域有变化）
            if 1000 < gray_variance < 10000:
                has_text = True
                text_confidence += 0.3
                reasons.append(f"适中灰度方差 ({gray_variance:.0f})")
            
            # 特征3: 直方图双峰（文字和背景）
            sorted_hist = sorted(hist, reverse=True)
            if len(sorted_hist) > 1:
                peak_ratio = sorted_hist[1] / sorted_hist[0] if sorted_hist[0] > 0 else 0
                if 0.2 < peak_ratio < 0.8:
                    has_text = True
                    text_confidence += 0.2
                    reasons.append(f"双峰直方图 (峰值比: {peak_ratio:.2f})")
            
            # 特征4: 图像尺寸比例（文字通常在一定比例内）
            width, height = img.size
            aspect_ratio = width / height
            if 0.5 < aspect_ratio < 3.0:
                text_confidence += 0.1
                reasons.append(f"合适宽高比 ({aspect_ratio:.2f})")
            
            # 特征5: 文件大小（文字图像通常较小）
            file_size = os.path.getsize(image_path)
            if file_size < 500000:  # 小于500KB
                text_confidence += 0.1
                reasons.append(f"文件大小适中 ({file_size/1024:.0f}KB)")
            
            return {
                'has_text': has_text,
                'text_confidence': min(text_confidence, 1.0),
                'reasons': reasons,
                'features': {
                    'edge_density': edge_density,
                    'gray_variance': gray_variance,
                    'histogram_peak': hist_peak_pos,
                    'image_size': img.size,
                    'file_size': file_size,
                    'aspect_ratio': aspect_ratio
                }
            }
            
        except Exception as e:
            print(f"[SimpleTextExtractor] 特征分析失败: {e}")
            return {"has_text": False, "reason": f"分析失败: {e}"}
    
    def extract_text(self, image_path: str) -> Optional[Dict[str, Any]]:
        """提取文字 - 先尝试OCR，失败则使用特征分析"""
        if not os.path.exists(image_path):
            print(f"[SimpleTextExtractor] 文件不存在: {image_path}")
            return None
        
        # 方法1: 尝试OCR
        if self.check_ocr():
            try:
                import easyocr
                reader = easyocr.Reader(['ch_sim', 'en'])
                
                start_time = time.time()
                result = reader.readtext(image_path)
                elapsed = time.time() - start_time
                
                if result:
                    text_results = []
                    all_text = []
                    total_confidence = 0
                    
                    for item in result:
                        bbox, text, confidence = item
                        text_results.append({
                            'text': text,
                            'confidence': confidence,
                            'bbox': bbox
                        })
                        all_text.append(text)
                        total_confidence += confidence
                    
                    return {
                        'text_results': text_results,
                        'all_text': ' '.join(all_text),
                        'total_regions': len(text_results),
                        'avg_confidence': total_confidence / len(text_results) if text_results else 0,
                        'elapsed_time': elapsed,
                        'method': 'easyocr',
                        'success': True
                    }
            except Exception as e:
                print(f"[SimpleTextExtractor] OCR提取失败: {e}")
        
        # 方法2: 特征分析
        features = self.analyze_text_features(image_path)
        
        if features.get('has_text', False):
            return {
                'text_results': [],
                'all_text': f"[基于特征分析] 图像可能包含文字 (置信度: {features['text_confidence']:.1%})",
                'total_regions': 0,
                'avg_confidence': features['text_confidence'],
                'elapsed_time': 0,
                'method': 'feature_analysis',
                'success': False,
                'features': features
            }
        else:
            return {
                'text_results': [],
                'all_text': "未检测到文字内容",
                'total_regions': 0,
                'avg_confidence': 0,
                'elapsed_time': 0,
                'method': 'feature_analysis',
                'success': False,
                'features': features
            }
    
    def format_text_result(self, ocr_result: Dict[str, Any]) -> str:
        """格式化文字提取结果"""
        if not ocr_result:
            return "文字提取失败"
        
        lines = []
        lines.append("📝 **文字内容分析:**")
        lines.append("=" * 50)
        
        # 基本信息
        lines.append(f"• 分析方法: {ocr_result.get('method', '未知')}")
        
        if ocr_result.get('success', False):
            lines.append(f"• 文字区域: {ocr_result.get('total_regions', 0)} 个")
            lines.append(f"• 平均置信度: {ocr_result.get('avg_confidence', 0):.1%}")
            lines.append(f"• 处理时间: {ocr_result.get('elapsed_time', 0):.2f}秒")
            lines.append("")
            
            # 详细文字结果
            text_results = ocr_result.get('text_results', [])
            if text_results:
                lines.append("📋 **检测到的文字:**")
                for i, text_info in enumerate(text_results[:5]):  # 最多显示5个区域
                    text = text_info.get('text', '')
                    conf = text_info.get('confidence', 0)
                    lines.append(f"  {i+1}. [{conf:.1%}] {text}")
                if len(text_results) > 5:
                    lines.append(f"  ... 还有 {len(text_results) - 5} 个文字区域")
                lines.append("")
            
            # 完整文字内容
            all_text = ocr_result.get('all_text', '')
            if all_text and all_text != "[基于特征分析] 图像可能包含文字":
                lines.append("📄 **提取的文字内容:**")
                lines.append("-" * 40)
                lines.append(all_text[:800])  # 最多显示800字符
                if len(all_text) > 800:
                    lines.append(f"... (还有 {len(all_text) - 800} 个字符)")
                lines.append("-" * 40)
        else:
            # 特征分析结果
            all_text = ocr_result.get('all_text', '')
            lines.append(f"• 结果: {all_text}")
            
            features = ocr_result.get('features', {})
            if features.get('reasons'):
                lines.append("")
                lines.append("🔍 **分析依据:**")
                for reason in features['reasons']:
                    lines.append(f"  • {reason}")
        
        return '\n'.join(lines)

# 全局实例
_simple_text_extractor_instance = None

def get_simple_text_extractor():
    """获取简单文字提取器实例"""
    global _simple_text_extractor_instance
    if _simple_text_extractor_instance is None:
        _simple_text_extractor_instance = SimpleTextExtractor()
    return _simple_text_extractor_instance

def extract_text_from_image_simple(image_path: str) -> str:
    """从图片中提取文字（简单版本）"""
    extractor = get_simple_text_extractor()
    result = extractor.extract_text(image_path)
    return extractor.format_text_result(result)

def test_simple_text_extraction():
    """测试简单文字提取"""
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg",
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-20 104554.png",
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n{'='*60}")
            print(f"测试图片: {os.path.basename(img_path)}")
            print(f"{'='*60}")
            
            result = extract_text_from_image_simple(img_path)
            print(result)
        else:
            print(f"文件不存在: {img_path}")

if __name__ == "__main__":
    test_simple_text_extraction()