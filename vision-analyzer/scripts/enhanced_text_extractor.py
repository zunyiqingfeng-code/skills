#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
增强文字提取器 - 结合离线分析和OCR功能
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
import traceback

try:
    from PIL import Image, ImageEnhance, ImageFilter
    import numpy as np
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("警告: PIL/Pillow 或 numpy 未安装")

class EnhancedTextExtractor:
    """增强文字提取器 - 结合多种方法"""
    
    def __init__(self):
        self.easyocr_reader = None
        self.easyocr_loaded = False
        self.offline_analyzer = None
        
    def init_offline_analyzer(self):
        """初始化离线分析器"""
        if self.offline_analyzer is None:
            from offline_text_analyzer import OfflineTextAnalyzer
            self.offline_analyzer = OfflineTextAnalyzer()
        return self.offline_analyzer
    
    def try_load_easyocr(self) -> bool:
        """尝试加载EasyOCR（带错误处理）"""
        if self.easyocr_loaded:
            return True
            
        try:
            import easyocr
            
            # 设置模型存储路径
            model_dir = Path.home() / ".EasyOCR" / "model"
            model_dir.mkdir(parents=True, exist_ok=True)
            
            # 尝试加载，设置超时
            print("[EnhancedTextExtractor] 正在加载EasyOCR...")
            start_time = time.time()
            
            # 使用较小的超时，避免长时间等待
            import threading
            load_result = [None]
            load_error = [None]
            
            def load_worker():
                try:
                    self.easyocr_reader = easyocr.Reader(['ch_sim', 'en'])
                    load_result[0] = True
                except Exception as e:
                    load_error[0] = e
                    load_result[0] = False
            
            thread = threading.Thread(target=load_worker)
            thread.daemon = True
            thread.start()
            thread.join(timeout=30)  # 30秒超时
            
            if thread.is_alive():
                print("[EnhancedTextExtractor] EasyOCR加载超时，使用离线模式")
                return False
            
            if load_result[0]:
                self.easyocr_loaded = True
                elapsed = time.time() - start_time
                print(f"[EnhancedTextExtractor] EasyOCR加载成功 ({elapsed:.1f}秒)")
                return True
            else:
                print(f"[EnhancedTextExtractor] EasyOCR加载失败: {load_error[0]}")
                return False
                
        except Exception as e:
            print(f"[EnhancedTextExtractor] EasyOCR初始化失败: {e}")
            return False
    
    def extract_with_easyocr(self, image_path: str) -> Optional[Dict[str, Any]]:
        """使用EasyOCR提取文字"""
        if not self.try_load_easyocr():
            return None
            
        try:
            start_time = time.time()
            result = self.easyocr_reader.readtext(image_path)
            elapsed = time.time() - start_time
            
            if not result:
                return None
                
            # 处理结果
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
            print(f"[EnhancedTextExtractor] EasyOCR提取失败: {e}")
            return None
    
    def preprocess_image_for_ocr(self, image_path: str) -> Optional[str]:
        """预处理图像以提高OCR准确率"""
        if not HAS_PIL:
            return None
            
        try:
            img = Image.open(image_path)
            
            # 转换为灰度
            if img.mode != 'L':
                img = img.convert('L')
            
            # 增强对比度
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.0)
            
            # 锐化
            img = img.filter(ImageFilter.SHARPEN)
            
            # 二值化
            img_array = np.array(img)
            threshold = np.mean(img_array)
            binary_array = (img_array > threshold).astype(np.uint8) * 255
            img = Image.fromarray(binary_array)
            
            # 保存预处理后的图像
            temp_dir = Path(image_path).parent / "temp_ocr"
            temp_dir.mkdir(exist_ok=True)
            temp_path = temp_dir / f"preprocessed_{int(time.time())}.png"
            img.save(temp_path)
            
            return str(temp_path)
        except Exception as e:
            print(f"[EnhancedTextExtractor] 图像预处理失败: {e}")
            return None
    
    def extract_text_combined(self, image_path: str) -> Dict[str, Any]:
        """组合提取文字 - 尝试多种方法"""
        if not os.path.exists(image_path):
            return {"error": f"文件不存在: {image_path}"}
        
        start_time = time.time()
        
        # 方法1: 尝试EasyOCR
        ocr_result = self.extract_with_easyocr(image_path)
        
        # 方法2: 如果OCR失败，尝试预处理后再次OCR
        if not ocr_result or not ocr_result.get('all_text'):
            preprocessed_path = self.preprocess_image_for_ocr(image_path)
            if preprocessed_path:
                ocr_result = self.extract_with_easyocr(preprocessed_path)
                # 清理临时文件
                try:
                    os.remove(preprocessed_path)
                except:
                    pass
        
        # 方法3: 离线分析
        offline_analyzer = self.init_offline_analyzer()
        offline_analysis = offline_analyzer.analyze_image_structure(image_path)
        text_inference = offline_analyzer.infer_text_content(offline_analysis, image_path)
        
        elapsed = time.time() - start_time
        
        # 组合结果
        if ocr_result and ocr_result.get('all_text') and ocr_result.get('success', False):
            # OCR成功
            result = ocr_result.copy()
            result['offline_analysis'] = offline_analysis
            result['text_inference'] = text_inference
            result['combined_elapsed'] = elapsed
            return result
        else:
            # OCR失败，使用离线分析
            return {
                'text_results': [],
                'all_text': text_inference,
                'total_regions': offline_analysis.get('text_regions_count', 0),
                'avg_confidence': 0.5,  # 中等置信度
                'elapsed_time': elapsed,
                'method': 'offline_analysis',
                'success': False,
                'offline_analysis': offline_analysis,
                'text_inference': text_inference,
                'combined_elapsed': elapsed
            }
    
    def format_extraction_result(self, result: Dict[str, Any]) -> str:
        """格式化提取结果"""
        if 'error' in result:
            return f"❌ 错误: {result['error']}"
        
        lines = []
        lines.append("📝 **文字提取结果**")
        lines.append("=" * 60)
        
        # 基本信息
        method = result.get('method', '未知')
        success = result.get('success', False)
        elapsed = result.get('combined_elapsed', result.get('elapsed_time', 0))
        
        lines.append(f"📁 文件: {result.get('filename', '未知')}")
        lines.append(f"⚙️  方法: {method} {'✅' if success else '⚠️'}")
        lines.append(f"⏱️  总耗时: {elapsed:.2f}秒")
        lines.append("")
        
        if success:
            # OCR成功的结果
            lines.append(f"✅ **OCR提取成功**")
            lines.append(f"• 文字区域: {result.get('total_regions', 0)} 个")
            lines.append(f"• 平均置信度: {result.get('avg_confidence', 0):.1%}")
            lines.append(f"• OCR耗时: {result.get('elapsed_time', 0):.2f}秒")
            lines.append("")
            
            # 显示部分文字
            text_results = result.get('text_results', [])
            if text_results:
                lines.append("📋 **检测到的文字区域:**")
                for i, text_info in enumerate(text_results[:8]):  # 最多显示8个区域
                    text = text_info.get('text', '')
                    conf = text_info.get('confidence', 0)
                    lines.append(f"  {i+1}. [{conf:.1%}] {text}")
                if len(text_results) > 8:
                    lines.append(f"  ... 还有 {len(text_results) - 8} 个文字区域")
                lines.append("")
            
            # 完整文字内容
            all_text = result.get('all_text', '')
            if all_text:
                lines.append("📄 **提取的文字内容:**")
                lines.append("-" * 40)
                # 清理多余空格
                cleaned_text = ' '.join(all_text.split())
                lines.append(cleaned_text[:1000])  # 最多显示1000字符
                if len(cleaned_text) > 1000:
                    lines.append(f"... (还有 {len(cleaned_text) - 1000} 个字符)")
                lines.append("-" * 40)
                
                # 文字统计
                lines.append("")
                lines.append("📊 **文字统计:**")
                lines.append(f"• 总字符数: {len(cleaned_text)}")
                chinese_count = sum(1 for c in cleaned_text if '\u4e00' <= c <= '\u9fff')
                lines.append(f"• 中文字符: {chinese_count}")
                english_count = sum(1 for c in cleaned_text if c.isalpha() and c.isascii())
                lines.append(f"• 英文字符: {english_count}")
                digit_count = sum(1 for c in cleaned_text if c.isdigit())
                lines.append(f"• 数字字符: {digit_count}")
        else:
            # 离线分析结果
            lines.append("⚠️ **OCR提取失败，使用离线分析**")
            lines.append("")
            
            text_inference = result.get('text_inference', '')
            if text_inference:
                lines.append("🤖 **内容推断:**")
                lines.append("-" * 40)
                lines.append(text_inference)
                lines.append("-" * 40)
                lines.append("")
            
            offline_analysis = result.get('offline_analysis', {})
            if 'error' not in offline_analysis:
                lines.append("🔬 **技术分析:**")
                lines.append(f"  • 可能文字区域: {offline_analysis.get('text_regions_count', 0)}个")
                lines.append(f"  • 边缘密度: {offline_analysis.get('edge_density', 0):.2%}")
                lines.append(f"  • 对比度: {offline_analysis.get('contrast', 0)}")
                lines.append(f"  • 文件大小: {offline_analysis.get('file_size', 0)/1024:.1f}KB")
        
        # 建议
        lines.append("")
        lines.append("💡 **建议:**")
        if success:
            if result.get('avg_confidence', 0) > 0.8:
                lines.append("  • ✅ OCR准确率很高，文字提取成功")
            elif result.get('avg_confidence', 0) > 0.5:
                lines.append("  • ⚠️ OCR准确率一般，建议人工核对")
            else:
                lines.append("  • ❌ OCR准确率较低，可能需要预处理")
        else:
            lines.append("  • 🔄 建议检查网络连接或手动下载OCR模型")
            lines.append("  • 📸 可以尝试截图更清晰的图像")
        
        return '\n'.join(lines)
    
    def extract_and_format(self, image_path: str) -> str:
        """提取并格式化文字结果"""
        if not os.path.exists(image_path):
            return f"❌ 文件不存在: {image_path}"
        
        # 添加文件名到结果
        result = self.extract_text_combined(image_path)
        result['filename'] = os.path.basename(image_path)
        
        return self.format_extraction_result(result)

# 全局实例
_enhanced_text_extractor_instance = None

def get_enhanced_text_extractor():
    """获取增强文字提取器实例"""
    global _enhanced_text_extractor_instance
    if _enhanced_text_extractor_instance is None:
        _enhanced_text_extractor_instance = EnhancedTextExtractor()
    return _enhanced_text_extractor_instance

def extract_text_enhanced(image_path: str) -> str:
    """增强文字提取"""
    extractor = get_enhanced_text_extractor()
    return extractor.extract_and_format(image_path)

def test_enhanced_extraction():
    """测试增强文字提取"""
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-15 012300.png",
        r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg",
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n{'='*80}")
            print(f"测试图片: {os.path.basename(img_path)}")
            print(f"{'='*80}")
            
            result = extract_text_enhanced(img_path)
            print(result)
        else:
            print(f"文件不存在: {img_path}")

if __name__ == "__main__":
    test_enhanced_extraction()