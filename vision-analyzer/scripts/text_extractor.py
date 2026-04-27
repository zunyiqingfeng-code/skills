#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
文字提取器 - 专门提取图片中的文字内容
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
import traceback

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("警告: PIL/Pillow 未安装，无法处理图片")

class TextExtractor:
    """文字提取器"""
    
    def __init__(self):
        self.easyocr_reader = None
        self.easyocr_loaded = False
        self.pytesseract_available = False
        
    def load_easyocr(self) -> bool:
        """加载 EasyOCR"""
        if self.easyocr_loaded:
            return True
            
        try:
            import easyocr
            self.easyocr_reader = easyocr.Reader(['ch_sim', 'en'])
            self.easyocr_loaded = True
            print("[TextExtractor] EasyOCR 加载成功")
            return True
        except Exception as e:
            print(f"[TextExtractor] EasyOCR 加载失败: {e}")
            return False
    
    def load_pytesseract(self) -> bool:
        """检查 pytesseract 是否可用"""
        try:
            import pytesseract
            # 检查 tesseract 是否在 PATH 中
            pytesseract.get_tesseract_version()
            self.pytesseract_available = True
            print("[TextExtractor] pytesseract 可用")
            return True
        except Exception as e:
            print(f"[TextExtractor] pytesseract 不可用: {e}")
            # 尝试设置tesseract路径
            try:
                import pytesseract
                # 常见Windows安装路径
                tesseract_paths = [
                    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                    r"D:\Program Files\Tesseract-OCR\tesseract.exe",
                    r"D:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                ]
                for path in tesseract_paths:
                    if os.path.exists(path):
                        pytesseract.pytesseract.tesseract_cmd = path
                        print(f"[TextExtractor] 找到tesseract: {path}")
                        self.pytesseract_available = True
                        return True
            except Exception as e2:
                print(f"[TextExtractor] 设置tesseract路径失败: {e2}")
            return False
    
    def extract_with_easyocr(self, image_path: str) -> Optional[Dict[str, Any]]:
        """使用 EasyOCR 提取文字"""
        if not self.load_easyocr():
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
                'method': 'easyocr'
            }
        except Exception as e:
            print(f"[TextExtractor] EasyOCR 提取失败: {e}")
            return None
    
    def extract_with_pytesseract(self, image_path: str) -> Optional[Dict[str, Any]]:
        """使用 pytesseract 提取文字"""
        if not self.load_pytesseract():
            return None
            
        try:
            import pytesseract
            from PIL import Image
            
            start_time = time.time()
            img = Image.open(image_path)
            
            # 尝试多种语言配置
            configs = [
                '--oem 3 --psm 6',  # 假设为统一文本块
                '--oem 3 --psm 3',  # 完全自动页面分割，但无OSD
                '--oem 3 --psm 1',  # 自动页面分割与OSD
            ]
            
            best_text = ""
            best_conf = 0
            
            for config in configs:
                try:
                    data = pytesseract.image_to_data(img, lang='chi_sim+eng', config=config, output_type=pytesseract.Output.DICT)
                    
                    # 提取文字和置信度
                    texts = []
                    confidences = []
                    
                    for i in range(len(data['text'])):
                        text = data['text'][i].strip()
                        conf = int(data['conf'][i])
                        
                        if text and conf > 0:
                            texts.append(text)
                            confidences.append(conf / 100.0)  # 转换为0-1范围
                    
                    if texts:
                        avg_conf = sum(confidences) / len(confidences)
                        if avg_conf > best_conf:
                            best_conf = avg_conf
                            best_text = ' '.join(texts)
                except Exception as e:
                    continue
            
            elapsed = time.time() - start_time
            
            if not best_text:
                return None
                
            return {
                'text_results': [{'text': best_text, 'confidence': best_conf, 'bbox': None}],
                'all_text': best_text,
                'total_regions': 1,
                'avg_confidence': best_conf,
                'elapsed_time': elapsed,
                'method': 'pytesseract'
            }
        except Exception as e:
            print(f"[TextExtractor] pytesseract 提取失败: {e}")
            return None
    
    def extract_text(self, image_path: str) -> Optional[Dict[str, Any]]:
        """提取文字 - 尝试多种方法"""
        if not HAS_PIL:
            return None
            
        # 检查文件是否存在
        if not os.path.exists(image_path):
            print(f"[TextExtractor] 文件不存在: {image_path}")
            return None
        
        # 方法1: 尝试 EasyOCR
        result = self.extract_with_easyocr(image_path)
        if result and result.get('all_text'):
            return result
        
        # 方法2: 尝试 pytesseract
        result = self.extract_with_pytesseract(image_path)
        if result and result.get('all_text'):
            return result
        
        # 方法3: 简单图像处理尝试
        try:
            from PIL import Image
            import numpy as np
            
            img = Image.open(image_path)
            
            # 转换为灰度
            if img.mode != 'L':
                img = img.convert('L')
            
            # 增强对比度
            from PIL import ImageEnhance
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.0)
            
            # 二值化
            img_array = np.array(img)
            threshold = np.mean(img_array)
            binary_array = (img_array > threshold).astype(np.uint8) * 255
            binary_img = Image.fromarray(binary_array)
            
            # 保存临时文件用于OCR
            temp_path = Path(image_path).parent / f"temp_ocr_{int(time.time())}.png"
            binary_img.save(temp_path)
            
            # 再次尝试OCR
            result = self.extract_with_easyocr(str(temp_path))
            if not result:
                result = self.extract_with_pytesseract(str(temp_path))
            
            # 清理临时文件
            try:
                os.remove(temp_path)
            except:
                pass
            
            return result
        except Exception as e:
            print(f"[TextExtractor] 图像预处理失败: {e}")
            return None
    
    def format_text_result(self, ocr_result: Dict[str, Any]) -> str:
        """格式化文字提取结果"""
        if not ocr_result or not ocr_result.get('all_text'):
            return "未检测到文字内容"
        
        lines = []
        lines.append("📝 **文字内容提取结果:**")
        lines.append("=" * 50)
        
        # 基本信息
        lines.append(f"• 提取方法: {ocr_result.get('method', '未知')}")
        lines.append(f"• 文字区域: {ocr_result.get('total_regions', 0)} 个")
        lines.append(f"• 平均置信度: {ocr_result.get('avg_confidence', 0):.1%}")
        lines.append(f"• 处理时间: {ocr_result.get('elapsed_time', 0):.2f}秒")
        lines.append("")
        
        # 详细文字结果
        text_results = ocr_result.get('text_results', [])
        if len(text_results) > 1:
            lines.append("📋 **详细文字区域:**")
            for i, text_info in enumerate(text_results[:10]):  # 最多显示10个区域
                text = text_info.get('text', '')
                conf = text_info.get('confidence', 0)
                lines.append(f"  {i+1}. [{conf:.1%}] {text}")
            if len(text_results) > 10:
                lines.append(f"  ... 还有 {len(text_results) - 10} 个文字区域")
            lines.append("")
        
        # 完整文字内容
        all_text = ocr_result.get('all_text', '')
        lines.append("📄 **完整文字内容:**")
        lines.append("-" * 40)
        lines.append(all_text[:1000])  # 最多显示1000字符
        if len(all_text) > 1000:
            lines.append(f"... (还有 {len(all_text) - 1000} 个字符)")
        lines.append("-" * 40)
        
        # 文字统计
        lines.append("")
        lines.append("📊 **文字统计:**")
        lines.append(f"• 总字符数: {len(all_text)}")
        lines.append(f"• 中文字符: {sum(1 for c in all_text if '\u4e00' <= c <= '\u9fff')}")
        lines.append(f"• 英文字符: {sum(1 for c in all_text if c.isalpha() and c.isascii())}")
        lines.append(f"• 数字字符: {sum(1 for c in all_text if c.isdigit())}")
        lines.append(f"• 标点符号: {sum(1 for c in all_text if c in '，。！？；：""''、（）【】《》.,!?;:""''()[]{}')}")
        
        return '\n'.join(lines)

# 全局实例
_text_extractor_instance = None

def get_text_extractor():
    """获取文字提取器实例"""
    global _text_extractor_instance
    if _text_extractor_instance is None:
        _text_extractor_instance = TextExtractor()
    return _text_extractor_instance

def extract_text_from_image(image_path: str) -> str:
    """从图片中提取文字"""
    extractor = get_text_extractor()
    result = extractor.extract_text(image_path)
    return extractor.format_text_result(result)

def test_text_extraction():
    """测试文字提取"""
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg",
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-20 104554.png",
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n{'='*60}")
            print(f"测试图片: {os.path.basename(img_path)}")
            print(f"{'='*60}")
            
            result = extract_text_from_image(img_path)
            print(result)
        else:
            print(f"文件不存在: {img_path}")

if __name__ == "__main__":
    test_text_extraction()