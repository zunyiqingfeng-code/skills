#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
离线文字分析器 - 不依赖网络下载
基于图像特征分析文字存在性和内容推断
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
import traceback

try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
    import numpy as np
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("警告: PIL/Pillow 或 numpy 未安装")

class OfflineTextAnalyzer:
    """离线文字分析器"""
    
    def __init__(self):
        self.font_cache = {}
        
    def load_font(self, size=20):
        """加载字体（尝试多种字体）"""
        if size in self.font_cache:
            return self.font_cache[size]
            
        font_paths = [
            r"C:\Windows\Fonts\msyh.ttc",  # 微软雅黑
            r"C:\Windows\Fonts\simhei.ttf",  # 黑体
            r"C:\Windows\Fonts\simsun.ttc",  # 宋体
            r"C:\Windows\Fonts\arial.ttf",  # Arial
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    font = ImageFont.truetype(font_path, size)
                    self.font_cache[size] = font
                    return font
                except:
                    continue
        
        # 使用默认字体
        self.font_cache[size] = ImageFont.load_default()
        return self.font_cache[size]
    
    def analyze_image_structure(self, image_path: str) -> Dict[str, Any]:
        """分析图像结构特征"""
        if not HAS_PIL:
            return {"error": "PIL不可用"}
            
        try:
            img = Image.open(image_path)
            width, height = img.size
            
            # 转换为灰度
            if img.mode != 'L':
                gray_img = img.convert('L')
            else:
                gray_img = img
            
            # 转换为numpy数组
            gray_array = np.array(gray_img)
            
            # 1. 边缘检测
            edges = gray_img.filter(ImageFilter.FIND_EDGES)
            edges_array = np.array(edges)
            edge_density = (edges_array > 50).sum() / edges_array.size
            
            # 2. 计算直方图
            hist = gray_img.histogram()
            hist_peak = max(hist)
            hist_peak_pos = hist.index(hist_peak)
            
            # 3. 计算对比度
            min_val = gray_array.min()
            max_val = gray_array.max()
            contrast = max_val - min_val
            
            # 4. 计算纹理特征
            from scipy import ndimage
            sobel_x = ndimage.sobel(gray_array, axis=0)
            sobel_y = ndimage.sobel(gray_array, axis=1)
            gradient_magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
            texture_strength = gradient_magnitude.mean()
            
            # 5. 检测规则区域（可能为文字区域）
            # 使用滑动窗口检测高对比度区域
            window_size = 20
            text_regions = []
            
            for y in range(0, height - window_size, window_size//2):
                for x in range(0, width - window_size, window_size//2):
                    window = gray_array[y:y+window_size, x:x+window_size]
                    if window.size == 0:
                        continue
                    
                    window_contrast = window.max() - window.min()
                    window_std = window.std()
                    
                    # 文字区域特征：中等对比度、中等标准差
                    if 50 < window_contrast < 200 and 20 < window_std < 100:
                        text_regions.append({
                            'x': x, 'y': y, 
                            'contrast': window_contrast,
                            'std': window_std
                        })
            
            # 6. 分析颜色模式（如果是彩色图像）
            color_info = {}
            if img.mode in ['RGB', 'RGBA']:
                rgb_array = np.array(img)
                if len(rgb_array.shape) == 3:
                    # 计算主要颜色
                    unique_colors = np.unique(rgb_array.reshape(-1, rgb_array.shape[2]), axis=0)
                    color_info['unique_colors_count'] = len(unique_colors)
                    
                    # 检查是否为界面截图（通常有少量主要颜色）
                    if len(unique_colors) < 50:
                        color_info['likely_ui'] = True
                    else:
                        color_info['likely_ui'] = False
            
            return {
                'dimensions': (width, height),
                'aspect_ratio': width / height,
                'edge_density': edge_density,
                'contrast': contrast,
                'texture_strength': texture_strength,
                'histogram_peak': hist_peak_pos,
                'text_regions_count': len(text_regions),
                'text_regions': text_regions[:10],  # 只保留前10个
                'color_info': color_info,
                'file_size': os.path.getsize(image_path),
                'is_grayscale': img.mode == 'L'
            }
            
        except Exception as e:
            print(f"[OfflineTextAnalyzer] 结构分析失败: {e}")
            return {"error": str(e)}
    
    def infer_text_content(self, analysis: Dict[str, Any], image_path: str) -> str:
        """推断可能的文字内容"""
        if 'error' in analysis:
            return f"分析失败: {analysis['error']}"
        
        inferences = []
        
        # 基于图像特征推断
        edge_density = analysis.get('edge_density', 0)
        text_regions = analysis.get('text_regions_count', 0)
        contrast = analysis.get('contrast', 0)
        file_size = analysis.get('file_size', 0)
        aspect_ratio = analysis.get('aspect_ratio', 1.0)
        
        # 1. 判断是否为截图
        is_screenshot = False
        if file_size < 500000:  # 小于500KB
            if 0.8 < aspect_ratio < 2.5:  # 常见屏幕比例
                if edge_density > 0.03:  # 有一定边缘
                    is_screenshot = True
                    inferences.append("📱 可能为屏幕截图")
        
        # 2. 判断文字密集程度
        if text_regions > 5:
            inferences.append(f"📄 检测到 {text_regions} 个可能文字区域")
            if text_regions > 20:
                inferences.append("📚 文字密集，可能为文档或文章")
            elif text_regions > 10:
                inferences.append("📋 中等文字密度，可能为界面或表格")
        
        # 3. 基于对比度判断
        if contrast > 150:
            inferences.append("⚫⚪ 高对比度，文字可能清晰可读")
        elif contrast < 50:
            inferences.append("🌫️ 低对比度，文字可能模糊")
        
        # 4. 基于文件名推断
        filename = os.path.basename(image_path).lower()
        if '截图' in filename or 'screenshot' in filename:
            inferences.append("🖥️ 文件名提示为截图")
        if '小红书' in filename:
            inferences.append("📱 可能为小红书界面")
        if '微信' in filename or 'wechat' in filename:
            inferences.append("💬 可能为微信界面")
        if '网页' in filename or 'web' in filename:
            inferences.append("🌐 可能为网页截图")
        
        # 5. 基于颜色信息推断
        color_info = analysis.get('color_info', {})
        if color_info.get('likely_ui', False):
            inferences.append("🎨 颜色模式提示为软件界面")
        
        # 6. 基于文件大小推断
        if file_size < 100000:  # 小于100KB
            inferences.append("📦 文件较小，可能主要为文字内容")
        elif file_size > 1000000:  # 大于1MB
            inferences.append("🖼️ 文件较大，可能包含复杂图像")
        
        if not inferences:
            return "基于图像特征分析，未发现明显文字特征"
        
        return "\n".join(inferences)
    
    def generate_text_analysis_report(self, image_path: str) -> str:
        """生成文字分析报告"""
        if not os.path.exists(image_path):
            return f"文件不存在: {image_path}"
        
        start_time = time.time()
        
        # 分析图像结构
        analysis = self.analyze_image_structure(image_path)
        
        # 推断文字内容
        text_inference = self.infer_text_content(analysis, image_path)
        
        elapsed = time.time() - start_time
        
        # 生成报告
        lines = []
        lines.append("📝 **离线文字分析报告**")
        lines.append("=" * 60)
        lines.append(f"📁 文件: {os.path.basename(image_path)}")
        lines.append(f"⏱️  分析时间: {elapsed:.2f}秒")
        lines.append("")
        
        # 技术特征
        if 'error' not in analysis:
            lines.append("🔬 **技术特征分析:**")
            lines.append(f"  • 尺寸: {analysis.get('dimensions', (0, 0))[0]}×{analysis.get('dimensions', (0, 0))[1]}")
            lines.append(f"  • 宽高比: {analysis.get('aspect_ratio', 0):.2f}")
            lines.append(f"  • 边缘密度: {analysis.get('edge_density', 0):.2%}")
            lines.append(f"  • 对比度范围: {analysis.get('contrast', 0)}")
            lines.append(f"  • 纹理强度: {analysis.get('texture_strength', 0):.1f}")
            lines.append(f"  • 可能文字区域: {analysis.get('text_regions_count', 0)}个")
            lines.append(f"  • 文件大小: {analysis.get('file_size', 0)/1024:.1f}KB")
            lines.append(f"  • 灰度图像: {'是' if analysis.get('is_grayscale', False) else '否'}")
            lines.append("")
        
        # 文字内容推断
        lines.append("🤖 **文字内容推断:**")
        lines.append("-" * 40)
        lines.append(text_inference)
        lines.append("-" * 40)
        
        # 建议
        lines.append("")
        lines.append("💡 **建议:**")
        if analysis.get('text_regions_count', 0) > 0:
            lines.append("  • 图像可能包含文字内容")
            lines.append("  • 建议使用OCR工具提取具体文字")
        else:
            lines.append("  • 图像可能主要为图形内容")
            lines.append("  • 文字内容较少或不存在")
        
        return '\n'.join(lines)
    
    def create_visual_analysis(self, image_path: str) -> Optional[str]:
        """创建可视化分析（标记可能文字区域）"""
        if not HAS_PIL:
            return None
            
        try:
            img = Image.open(image_path)
            draw = ImageDraw.Draw(img)
            
            # 分析结构
            analysis = self.analyze_image_structure(image_path)
            if 'error' in analysis:
                return None
            
            # 标记可能文字区域
            text_regions = analysis.get('text_regions', [])
            for i, region in enumerate(text_regions[:5]):  # 最多标记5个区域
                x, y = region['x'], region['y']
                draw.rectangle([x, y, x+20, y+20], outline='red', width=2)
                draw.text((x, y-15), f"T{i+1}", fill='red', font=self.load_font(12))
            
            # 保存标记后的图像
            output_path = Path(image_path).parent / f"analyzed_{Path(image_path).name}"
            img.save(output_path)
            return str(output_path)
            
        except Exception as e:
            print(f"[OfflineTextAnalyzer] 可视化分析失败: {e}")
            return None

# 全局实例
_offline_text_analyzer_instance = None

def get_offline_text_analyzer():
    """获取离线文字分析器实例"""
    global _offline_text_analyzer_instance
    if _offline_text_analyzer_instance is None:
        _offline_text_analyzer_instance = OfflineTextAnalyzer()
    return _offline_text_analyzer_instance

def analyze_text_offline(image_path: str) -> str:
    """离线分析图片中的文字"""
    analyzer = get_offline_text_analyzer()
    return analyzer.generate_text_analysis_report(image_path)

def test_offline_analysis():
    """测试离线分析"""
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg",
        r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-20 104554.png",
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n{'='*60}")
            print(f"测试图片: {os.path.basename(img_path)}")
            print(f"{'='*60}")
            
            result = analyze_text_offline(img_path)
            print(result)
            
            # 尝试创建可视化分析
            visual_path = get_offline_text_analyzer().create_visual_analysis(img_path)
            if visual_path:
                print(f"\n🖼️ 可视化分析已保存: {visual_path}")
        else:
            print(f"文件不存在: {img_path}")

if __name__ == "__main__":
    test_offline_analysis()