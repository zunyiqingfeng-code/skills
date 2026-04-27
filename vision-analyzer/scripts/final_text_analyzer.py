#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最终文字分析器 - 智能选择最佳方法
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional
import traceback

class FinalTextAnalyzer:
    """最终文字分析器 - 智能选择方法"""
    
    def __init__(self):
        self.methods_tried = []
        self.best_result = None
        
    def analyze_with_methods(self, image_path: str) -> Dict[str, Any]:
        """使用多种方法分析文字"""
        if not os.path.exists(image_path):
            return {"error": f"文件不存在: {image_path}", "success": False}
        
        start_time = time.time()
        self.methods_tried = []
        self.best_result = None
        
        # 方法1: 尝试EasyOCR（如果可用）
        result1 = self._try_easyocr(image_path)
        if result1 and result1.get('success', False):
            elapsed = time.time() - start_time
            result1['total_elapsed'] = elapsed
            result1['methods_tried'] = self.methods_tried
            return result1
        
        # 方法2: 使用离线分析器
        result2 = self._use_offline_analyzer(image_path)
        elapsed = time.time() - start_time
        result2['total_elapsed'] = elapsed
        result2['methods_tried'] = self.methods_tried
        
        return result2
    
    def _try_easyocr(self, image_path: str) -> Optional[Dict[str, Any]]:
        """尝试使用EasyOCR"""
        self.methods_tried.append("easyocr")
        
        try:
            import easyocr
            
            print("[FinalTextAnalyzer] 尝试加载EasyOCR...")
            start_time = time.time()
            
            # 设置超时
            import threading
            load_result = [None]
            load_error = [None]
            
            def load_worker():
                try:
                    # 尝试从缓存加载
                    model_dir = Path.home() / ".EasyOCR" / "model"
                    reader = easyocr.Reader(
                        ['ch_sim', 'en'],
                        model_storage_directory=str(model_dir),
                        download_enabled=True,
                        gpu=False
                    )
                    load_result[0] = reader
                except Exception as e:
                    load_error[0] = e
            
            thread = threading.Thread(target=load_worker)
            thread.daemon = True
            thread.start()
            thread.join(timeout=60)  # 60秒超时
            
            if thread.is_alive():
                print("[FinalTextAnalyzer] EasyOCR加载超时")
                return None
            
            if load_result[0] is None:
                print(f"[FinalTextAnalyzer] EasyOCR加载失败: {load_error[0]}")
                return None
            
            reader = load_result[0]
            load_time = time.time() - start_time
            print(f"[FinalTextAnalyzer] EasyOCR加载成功 ({load_time:.1f}秒)")
            
            # 提取文字
            ocr_start = time.time()
            result = reader.readtext(image_path)
            ocr_time = time.time() - ocr_start
            
            if not result:
                print("[FinalTextAnalyzer] EasyOCR未检测到文字")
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
                'elapsed_time': ocr_time,
                'load_time': load_time,
                'method': 'easyocr',
                'success': True
            }
            
        except Exception as e:
            print(f"[FinalTextAnalyzer] EasyOCR异常: {e}")
            return None
    
    def _use_offline_analyzer(self, image_path: str) -> Dict[str, Any]:
        """使用离线分析器"""
        self.methods_tried.append("offline_analysis")
        
        try:
            from offline_text_analyzer import OfflineTextAnalyzer
            
            analyzer = OfflineTextAnalyzer()
            
            # 分析图像结构
            analysis = analyzer.analyze_image_structure(image_path)
            
            # 推断文字内容
            text_inference = analyzer.infer_text_content(analysis, image_path)
            
            # 生成详细报告
            filename = os.path.basename(image_path)
            
            return {
                'text_results': [],
                'all_text': text_inference,
                'total_regions': analysis.get('text_regions_count', 0),
                'avg_confidence': 0.5,  # 中等置信度
                'elapsed_time': 0,
                'method': 'offline_analysis',
                'success': False,
                'analysis': analysis,
                'filename': filename
            }
            
        except Exception as e:
            print(f"[FinalTextAnalyzer] 离线分析器异常: {e}")
            return {
                'error': f"离线分析失败: {e}",
                'success': False,
                'method': 'offline_analysis',
                'filename': os.path.basename(image_path)
            }
    
    def format_result(self, result: Dict[str, Any]) -> str:
        """格式化分析结果"""
        if 'error' in result:
            return f"❌ 错误: {result['error']}"
        
        lines = []
        lines.append("📝 **文字分析报告**")
        lines.append("=" * 60)
        
        # 基本信息
        filename = result.get('filename', os.path.basename('未知'))
        method = result.get('method', '未知')
        success = result.get('success', False)
        total_elapsed = result.get('total_elapsed', 0)
        
        lines.append(f"📁 文件: {filename}")
        lines.append(f"⚙️  方法: {method} {'✅' if success else '⚠️'}")
        lines.append(f"⏱️  总耗时: {total_elapsed:.2f}秒")
        
        methods_tried = result.get('methods_tried', [])
        if methods_tried:
            lines.append(f"🔧 尝试的方法: {', '.join(methods_tried)}")
        
        lines.append("")
        
        if success:
            # OCR成功的结果
            lines.append("✅ **OCR提取成功**")
            lines.append(f"• 文字区域: {result.get('total_regions', 0)} 个")
            lines.append(f"• 平均置信度: {result.get('avg_confidence', 0):.1%}")
            lines.append(f"• OCR耗时: {result.get('elapsed_time', 0):.2f}秒")
            
            if 'load_time' in result:
                lines.append(f"• 模型加载: {result.get('load_time', 0):.1f}秒")
            
            lines.append("")
            
            # 显示部分文字
            text_results = result.get('text_results', [])
            if text_results:
                lines.append("📋 **检测到的文字:**")
                for i, text_info in enumerate(text_results[:6]):  # 最多显示6个区域
                    text = text_info.get('text', '')
                    conf = text_info.get('confidence', 0)
                    lines.append(f"  {i+1}. [{conf:.1%}] {text}")
                if len(text_results) > 6:
                    lines.append(f"  ... 还有 {len(text_results) - 6} 个文字区域")
                lines.append("")
            
            # 完整文字内容
            all_text = result.get('all_text', '')
            if all_text:
                lines.append("📄 **提取的文字内容:**")
                lines.append("-" * 40)
                # 清理多余空格
                cleaned_text = ' '.join(all_text.split())
                lines.append(cleaned_text[:800])  # 最多显示800字符
                if len(cleaned_text) > 800:
                    lines.append(f"... (还有 {len(cleaned_text) - 800} 个字符)")
                lines.append("-" * 40)
        else:
            # 离线分析结果
            lines.append("⚠️ **使用离线分析**")
            lines.append("")
            
            all_text = result.get('all_text', '')
            if all_text:
                lines.append("🤖 **内容推断:**")
                lines.append("-" * 40)
                lines.append(all_text)
                lines.append("-" * 40)
                lines.append("")
            
            analysis = result.get('analysis', {})
            if 'error' not in analysis:
                lines.append("🔬 **技术分析:**")
                lines.append(f"  • 尺寸: {analysis.get('dimensions', (0, 0))[0]}×{analysis.get('dimensions', (0, 0))[1]}")
                lines.append(f"  • 可能文字区域: {analysis.get('text_regions_count', 0)}个")
                lines.append(f"  • 边缘密度: {analysis.get('edge_density', 0):.2%}")
                lines.append(f"  • 对比度: {analysis.get('contrast', 0)}")
                lines.append(f"  • 文件大小: {analysis.get('file_size', 0)/1024:.1f}KB")
        
        # 建议
        lines.append("")
        lines.append("💡 **建议:**")
        if success:
            if result.get('avg_confidence', 0) > 0.8:
                lines.append("  • ✅ OCR准确率很高")
            elif result.get('avg_confidence', 0) > 0.5:
                lines.append("  • ⚠️ 准确率一般，建议核对")
            else:
                lines.append("  • ❌ 准确率较低，建议预处理图像")
        else:
            lines.append("  • 🔄 建议下载OCR模型以获得更好效果")
            lines.append("  • 📥 运行: python download_easyocr_models.py")
        
        return '\n'.join(lines)

# 全局实例
_final_text_analyzer_instance = None

def get_final_text_analyzer():
    """获取最终文字分析器实例"""
    global _final_text_analyzer_instance
    if _final_text_analyzer_instance is None:
        _final_text_analyzer_instance = FinalTextAnalyzer()
    return _final_text_analyzer_instance

def analyze_text_final(image_path: str) -> str:
    """最终文字分析"""
    analyzer = get_final_text_analyzer()
    result = analyzer.analyze_with_methods(image_path)
    return analyzer.format_result(result)

def test_final_analyzer():
    """测试最终分析器"""
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-15 012300.png",
        r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg",
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n{'='*80}")
            print(f"测试图片: {os.path.basename(img_path)}")
            print(f"{'='*80}")
            
            result = analyze_text_final(img_path)
            print(result)
        else:
            print(f"文件不存在: {img_path}")

if __name__ == "__main__":
    test_final_analyzer()