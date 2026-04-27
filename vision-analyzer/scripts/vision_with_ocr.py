#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
视觉分析器 with OCR - 包含文字识别功能
"""

import os
import sys
import time
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path

class VisionWithOCR:
    """包含OCR功能的视觉分析器"""
    
    def __init__(self):
        self.easyocr_reader = None
        self.easyocr_loaded = False
        
    def load_easyocr(self):
        """加载EasyOCR"""
        if self.easyocr_loaded:
            return True
            
        try:
            print("[OCR] 加载EasyOCR...")
            import easyocr
            
            # 初始化reader，支持中文和英文
            self.easyocr_reader = easyocr.Reader(['ch_sim', 'en'])
            self.easyocr_loaded = True
            print("[OCR] EasyOCR加载成功")
            return True
            
        except Exception as e:
            print(f"[OCR] EasyOCR加载失败: {e}")
            return False
    
    def extract_text_with_easyocr(self, image_path):
        """使用EasyOCR提取文字"""
        if not self.load_easyocr():
            return None
        
        try:
            print("[OCR] 开始文字识别...")
            
            # 读取图片
            result = self.easyocr_reader.readtext(image_path)
            
            if not result:
                print("[OCR] 未识别到文字")
                return None
            
            print(f"[OCR] 识别到 {len(result)} 个文字区域")
            
            # 整理结果
            text_results = []
            all_text = []
            
            for i, (bbox, text, confidence) in enumerate(result, 1):
                text_info = {
                    'index': i,
                    'text': text,
                    'confidence': float(confidence),
                    'bbox': bbox
                }
                text_results.append(text_info)
                all_text.append(text)
                
                if i <= 5:  # 显示前5个结果
                    print(f"[OCR] {i}. '{text}' (置信度: {confidence:.2%})")
            
            return {
                'text_results': text_results,
                'all_text': ' '.join(all_text),
                'total_regions': len(result),
                'avg_confidence': np.mean([r['confidence'] for r in text_results]) if text_results else 0
            }
            
        except Exception as e:
            print(f"[OCR] 文字识别失败: {e}")
            return None
    
    def preprocess_image_for_ocr(self, image_path):
        """预处理图片以提高OCR准确率"""
        try:
            img = Image.open(image_path)
            
            # 转换为灰度图
            if img.mode != 'L':
                img = img.convert('L')
            
            # 增强对比度
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.0)
            
            # 增强锐度
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(2.0)
            
            # 二值化
            img = img.point(lambda x: 0 if x < 128 else 255, '1')
            
            # 保存预处理后的图片
            temp_path = Path(image_path).parent / f"preprocessed_{Path(image_path).name}"
            img.save(temp_path)
            
            return str(temp_path)
            
        except Exception as e:
            print(f"[OCR] 图片预处理失败: {e}")
            return image_path  # 返回原图
    
    def analyze_image_with_ocr(self, image_path, include_technical=True):
        """分析图片（包含OCR）"""
        start_time = time.time()
        
        if not os.path.exists(image_path):
            return f"错误: 图片文件不存在: {image_path}"
        
        try:
            print(f"[分析] 开始分析: {os.path.basename(image_path)}")
            
            # 1. OCR文字识别
            print("[分析] 进行OCR文字识别...")
            ocr_result = self.extract_text_with_easyocr(image_path)
            
            # 2. 技术分析（可选）
            technical_analysis = None
            if include_technical:
                print("[分析] 进行技术分析...")
                from instant_detailed_analysis import InstantDetailedAnalyzer
                analyzer = InstantDetailedAnalyzer()
                technical_analysis = analyzer.comprehensive_technical_analysis(image_path)
            
            elapsed = time.time() - start_time
            
            # 3. 生成报告
            return self.generate_report_with_ocr(
                image_path=image_path,
                ocr_result=ocr_result,
                technical_analysis=technical_analysis,
                elapsed=elapsed,
                include_technical=include_technical
            )
            
        except Exception as e:
            return f"分析失败: {type(e).__name__}: {str(e)}"
    
    def generate_report_with_ocr(self, image_path, ocr_result, technical_analysis, elapsed, include_technical=True):
        """生成包含OCR的报告"""
        
        lines = []
        lines.append("=" * 100)
        lines.append("🔤 图像分析报告 (包含文字识别)")
        lines.append("=" * 100)
        lines.append(f"📁 分析文件: {os.path.basename(image_path)}")
        lines.append(f"⏱️  分析时间: {elapsed:.2f} 秒")
        lines.append("=" * 100)
        
        # 1. OCR文字识别结果
        lines.append("\n📝 一、文字识别结果")
        lines.append("-" * 50)
        
        if ocr_result and ocr_result.get('text_results'):
            lines.append(f"📊 识别统计:")
            lines.append(f"  • 文字区域数量: {ocr_result['total_regions']}")
            lines.append(f"  • 平均置信度: {ocr_result['avg_confidence']:.2%}")
            
            lines.append("\n🔍 识别到的文字内容:")
            for text_info in ocr_result['text_results']:
                lines.append(f"  {text_info['index']:2d}. '{text_info['text']}' (置信度: {text_info['confidence']:.2%})")
            
            lines.append("\n📄 合并后的文字内容:")
            lines.append(f"  \"{ocr_result['all_text'][:500]}{'...' if len(ocr_result['all_text']) > 500 else ''}\"")
            
            # 文字内容分析
            lines.append("\n📈 文字内容分析:")
            text = ocr_result['all_text'].lower()
            
            # 检测语言
            chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
            english_words = len([w for w in text.split() if w.isalpha()])
            
            if chinese_chars > english_words * 2:
                lines.append("  • 主要语言: 中文")
            elif english_words > chinese_chars * 2:
                lines.append("  • 主要语言: 英文")
            else:
                lines.append("  • 语言: 中英文混合")
            
            # 检测常见内容类型
            if any(keyword in text for keyword in ['登录', '注册', '账号', '密码']):
                lines.append("  • 可能内容: 登录/注册界面")
            if any(keyword in text for keyword in ['设置', '选项', '配置', '偏好']):
                lines.append("  • 可能内容: 设置界面")
            if any(keyword in text for keyword in ['错误', '警告', '提示', '信息']):
                lines.append("  • 可能内容: 提示/错误信息")
            if any(keyword in text for keyword in ['菜单', '文件', '编辑', '查看']):
                lines.append("  • 可能内容: 软件菜单")
            if any(keyword in text for keyword in ['http', 'www.', '.com', '.cn']):
                lines.append("  • 可能内容: 网页内容")
            
        else:
            lines.append("❌ 未识别到文字内容")
            lines.append("  可能原因:")
            lines.append("  • 图片中没有文字")
            lines.append("  • 文字太小或模糊")
            lines.append("  • 文字颜色与背景对比度低")
            lines.append("  • 特殊字体难以识别")
        
        # 2. 技术分析（如果包含）
        if include_technical and technical_analysis and 'error' not in technical_analysis:
            lines.append("\n🔬 二、技术分析")
            lines.append("-" * 50)
            
            basic = technical_analysis.get('basic_info', {})
            brightness = technical_analysis.get('brightness_analysis', {})
            contrast = technical_analysis.get('contrast_analysis', {})
            
            lines.append(f"📏 图像尺寸: {basic.get('size', (0, 0))[0]} × {basic.get('size', (0, 0))[1]} 像素")
            lines.append(f"🎨 图像格式: {basic.get('format', '未知')}")
            lines.append(f"💡 亮度: {brightness.get('overall_brightness', 0):.1f}/255 ({brightness.get('brightness_percentage', 0):.1f}%)")
            lines.append(f"⚫⚪ 对比度: {contrast.get('contrast', 0):.1f}")
            
            # OCR友好度分析
            lines.append("\n📊 OCR友好度分析:")
            
            bright_pct = brightness.get('brightness_percentage', 0)
            contrast_val = contrast.get('contrast', 0)
            
            if bright_pct > 70 and contrast_val > 50:
                lines.append("  ✅ 优秀: 高亮度 + 高对比度，非常适合OCR")
            elif bright_pct > 50 and contrast_val > 30:
                lines.append("  👍 良好: 中等亮度 + 中等对比度，适合OCR")
            elif bright_pct < 30 or contrast_val < 20:
                lines.append("  ⚠️  较差: 低亮度或低对比度，可能影响OCR准确率")
            else:
                lines.append("  📝 一般: 可进行OCR识别")
            
            # 基于技术特征的建议
            lines.append("\n💡 改进建议:")
            if bright_pct < 40:
                lines.append("  • 提高图片亮度有助于文字识别")
            if contrast_val < 25:
                lines.append("  • 增加对比度可以提高OCR准确率")
        
        # 3. 综合分析
        lines.append("\n📈 三、综合分析")
        lines.append("-" * 50)
        
        # 基于文件名
        filename = os.path.basename(image_path).lower()
        if '截图' in filename or 'screenshot' in filename:
            lines.append("  📱 图像类型: 屏幕截图")
        
        # 基于OCR结果和技术分析
        if ocr_result and ocr_result.get('text_results'):
            text_count = ocr_result['total_regions']
            avg_conf = ocr_result['avg_confidence']
            
            lines.append(f"  📊 文字识别: {text_count} 个文字区域，平均置信度 {avg_conf:.2%}")
            
            if avg_conf > 0.8:
                lines.append("  ✅ OCR质量: 高 (置信度 > 80%)")
            elif avg_conf > 0.6:
                lines.append("  👍 OCR质量: 中 (置信度 60-80%)")
            else:
                lines.append("  ⚠️  OCR质量: 低 (置信度 < 60%)")
            
            # 分析文字内容特征
            if ocr_result['all_text']:
                text_length = len(ocr_result['all_text'])
                if text_length > 200:
                    lines.append("  📄 内容长度: 长文本")
                elif text_length > 50:
                    lines.append("  📄 内容长度: 中等文本")
                else:
                    lines.append("  📄 内容长度: 短文本")
        
        # 4. 使用建议
        lines.append("\n🎯 四、使用建议")
        lines.append("-" * 50)
        
        if ocr_result and ocr_result.get('text_results'):
            lines.append("  ✅ 这张图片包含可识别的文字内容")
            lines.append("  📋 您可以:")
            lines.append("    • 复制识别出的文字内容")
            lines.append("    • 基于文字内容进行进一步分析")
            lines.append("    • 搜索图片中的特定关键词")
        else:
            lines.append("  📸 这张图片可能主要是图像内容")
            lines.append("  🔍 您可以:")
            lines.append("    • 分析图像的颜色、布局等特征")
            lines.append("    • 识别图像中的物体和场景")
            lines.append("    • 进行图像风格分析")
        
        lines.append("\n" + "=" * 100)
        lines.append("✅ 分析完成 - 包含文字识别的图像分析报告")
        lines.append("=" * 100)
        
        return "\n".join(lines)

# 单例实例
_vision_with_ocr_instance = None

def get_vision_with_ocr():
    """获取OCR视觉分析器实例"""
    global _vision_with_ocr_instance
    if _vision_with_ocr_instance is None:
        _vision_with_ocr_instance = VisionWithOCR()
    return _vision_with_ocr_instance

def analyze_with_ocr(image_path, include_technical=True):
    """使用OCR分析图片"""
    analyzer = get_vision_with_ocr()
    return analyzer.analyze_image_with_ocr(image_path, include_technical)

def test_ocr_analysis():
    """测试OCR分析"""
    test_image = r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-20 104554.png"
    
    if not os.path.exists(test_image):
        print(f"测试图片不存在: {test_image}")
        return
    
    print("开始OCR图像分析...")
    result = analyze_with_ocr(test_image, include_technical=True)
    print(result)

if __name__ == "__main__":
    test_ocr_analysis()