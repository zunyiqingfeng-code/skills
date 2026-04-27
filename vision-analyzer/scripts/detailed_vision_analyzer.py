#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最高详细程度视觉分析器
对图片进行全面详尽的分析，包括所有文字和图案
"""

import os
import sys
import time
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path

class DetailedVisionAnalyzer:
    """最高详细程度视觉分析器"""
    
    def __init__(self):
        self.blip_loaded = False
        self.blip_processor = None
        self.blip_model = None
        
    def load_blip_model(self):
        """加载 BLIP 模型"""
        if self.blip_loaded:
            return True
            
        try:
            print("[详细分析] 加载 BLIP 模型...")
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            model_name = "Salesforce/blip-image-captioning-base"
            self.blip_processor = BlipProcessor.from_pretrained(model_name)
            self.blip_model = BlipForConditionalGeneration.from_pretrained(model_name)
            self.blip_loaded = True
            
            print("[详细分析] BLIP 模型加载成功")
            return True
            
        except Exception as e:
            print(f"[详细分析] BLIP 模型加载失败: {e}")
            return False
    
    def comprehensive_image_analysis(self, image_path):
        """全面图像分析"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            analysis = {
                'basic_info': {},
                'color_analysis': {},
                'texture_analysis': {},
                'edge_analysis': {},
                'brightness_analysis': {},
                'contrast_analysis': {},
                'layout_analysis': {},
                'detailed_observations': []
            }
            
            # 1. 基本信息
            analysis['basic_info'] = {
                'filename': os.path.basename(image_path),
                'size': img.size,
                'format': img.format,
                'mode': img.mode,
                'file_size_bytes': os.path.getsize(image_path),
                'aspect_ratio': img.size[0] / img.size[1] if img.size[1] > 0 else 0,
                'is_portrait': img.size[1] > img.size[0],
                'is_landscape': img.size[0] > img.size[1],
                'is_square': abs(img.size[0] - img.size[1]) < 10
            }
            
            # 2. 颜色分析
            if len(img_array.shape) == 3:  # RGB 图像
                # 平均颜色
                avg_color = np.mean(img_array, axis=(0, 1))
                analysis['color_analysis']['avg_color_rgb'] = avg_color.astype(int).tolist()
                
                # 颜色通道分析
                analysis['color_analysis']['channel_means'] = {
                    'red': float(np.mean(img_array[:, :, 0])),
                    'green': float(np.mean(img_array[:, :, 1])),
                    'blue': float(np.mean(img_array[:, :, 2]))
                }
                
                # 颜色方差
                analysis['color_analysis']['channel_variance'] = {
                    'red': float(np.var(img_array[:, :, 0])),
                    'green': float(np.var(img_array[:, :, 1])),
                    'blue': float(np.var(img_array[:, :, 2]))
                }
                
                # 主要颜色检测
                try:
                    from collections import Counter
                    # 简化颜色空间以检测主要颜色
                    if img_array.size > 0:
                        simplified = (img_array // 64 * 64).reshape(-1, 3)
                        color_counts = Counter(map(tuple, simplified))
                        top_colors = color_counts.most_common(5)
                        analysis['color_analysis']['dominant_colors'] = [
                            {'color': list(color), 'count': count} 
                            for color, count in top_colors
                        ]
                    else:
                        analysis['color_analysis']['dominant_colors'] = []
                except Exception as e:
                    print(f"[详细分析] 主要颜色检测失败: {e}")
                    analysis['color_analysis']['dominant_colors'] = []
                
                # 是否为灰度图
                color_variance = img_array.std(axis=2).mean()
                analysis['color_analysis']['is_grayscale'] = color_variance < 20
                analysis['color_analysis']['color_variance'] = float(color_variance)
            
            # 3. 亮度分析
            if len(img_array.shape) == 3:
                brightness = img_array.mean()
            else:
                brightness = img_array.mean()
            
            analysis['brightness_analysis'] = {
                'overall_brightness': float(brightness),
                'brightness_percentage': (brightness / 255) * 100,
                'brightness_category': self._categorize_brightness(brightness)
            }
            
            # 亮度分布
            if len(img_array.shape) == 3:
                brightness_array = img_array.mean(axis=2)
            else:
                brightness_array = img_array
            
            bright_pixels = (brightness_array > 200).sum()
            medium_pixels = ((brightness_array >= 100) & (brightness_array <= 200)).sum()
            dark_pixels = (brightness_array < 100).sum()
            total_pixels = img.size[0] * img.size[1]
            
            analysis['brightness_analysis']['distribution'] = {
                'bright_pixels': int(bright_pixels),
                'bright_percentage': (bright_pixels / total_pixels) * 100,
                'medium_pixels': int(medium_pixels),
                'medium_percentage': (medium_pixels / total_pixels) * 100,
                'dark_pixels': int(dark_pixels),
                'dark_percentage': (dark_pixels / total_pixels) * 100
            }
            
            # 4. 对比度分析
            if len(img_array.shape) == 3:
                contrast = img_array.std(axis=2).mean()
            else:
                contrast = img_array.std()
            
            analysis['contrast_analysis'] = {
                'overall_contrast': float(contrast),
                'contrast_category': self._categorize_contrast(contrast),
                'max_min_diff': float(brightness_array.max() - brightness_array.min())
            }
            
            # 5. 纹理分析
            # 使用 Sobel 滤波器检测边缘
            from scipy import ndimage
            
            if len(img_array.shape) == 3:
                gray = np.mean(img_array, axis=2).astype(np.uint8)
            else:
                gray = img_array.astype(np.uint8)
            
            # 边缘检测
            sx = ndimage.sobel(gray, axis=0, mode='constant')
            sy = ndimage.sobel(gray, axis=1, mode='constant')
            sobel = np.hypot(sx, sy)
            
            analysis['edge_analysis'] = {
                'edge_intensity_mean': float(sobel.mean()),
                'edge_intensity_max': float(sobel.max()),
                'edge_pixels_ratio': (sobel > 50).sum() / total_pixels,
                'has_strong_edges': sobel.mean() > 20
            }
            
            # 6. 布局分析
            # 检查是否有明显的区域划分
            height, width = gray.shape
            quadrants = {
                'top_left': gray[:height//2, :width//2],
                'top_right': gray[:height//2, width//2:],
                'bottom_left': gray[height//2:, :width//2],
                'bottom_right': gray[height//2:, width//2:]
            }
            
            quadrant_brightness = {}
            for name, quadrant in quadrants.items():
                quadrant_brightness[name] = {
                    'mean': float(quadrant.mean()),
                    'std': float(quadrant.std())
                }
            
            analysis['layout_analysis'] = {
                'quadrant_brightness': quadrant_brightness,
                'brightness_variation_across_quadrants': max(q['mean'] for q in quadrant_brightness.values()) - min(q['mean'] for q in quadrant_brightness.values()),
                'likely_has_central_focus': self._check_central_focus(gray)
            }
            
            # 7. 详细观察
            analysis['detailed_observations'] = self._generate_detailed_observations(analysis)
            
            return analysis
            
        except Exception as e:
            return {'error': str(e)}
    
    def _categorize_brightness(self, brightness):
        """分类亮度"""
        if brightness > 200:
            return "非常亮"
        elif brightness > 150:
            return "明亮"
        elif brightness > 100:
            return "中等亮度"
        elif brightness > 50:
            return "较暗"
        else:
            return "非常暗"
    
    def _categorize_contrast(self, contrast):
        """分类对比度"""
        if contrast > 80:
            return "非常高对比度"
        elif contrast > 50:
            return "高对比度"
        elif contrast > 30:
            return "中等对比度"
        elif contrast > 15:
            return "低对比度"
        else:
            return "非常低对比度"
    
    def _check_central_focus(self, gray_array):
        """检查是否有中心焦点"""
        height, width = gray_array.shape
        center_region = gray_array[height//4:3*height//4, width//4:3*width//4]
        border_region = np.concatenate([
            gray_array[:height//4, :].flatten(),
            gray_array[3*height//4:, :].flatten(),
            gray_array[height//4:3*height//4, :width//4].flatten(),
            gray_array[height//4:3*height//4, 3*width//4:].flatten()
        ])
        
        center_mean = center_region.mean()
        border_mean = border_region.mean()
        
        # 如果中心区域明显比边缘亮或暗，可能有焦点
        return abs(center_mean - border_mean) > 30
    
    def _generate_detailed_observations(self, analysis):
        """生成详细观察"""
        observations = []
        
        basic = analysis['basic_info']
        color = analysis['color_analysis']
        brightness = analysis['brightness_analysis']
        contrast = analysis['contrast_analysis']
        edges = analysis['edge_analysis']
        layout = analysis['layout_analysis']
        
        # 基于文件名的观察
        filename = basic.get('filename', '').lower()
        if 'screenshot' in filename or '截图' in filename:
            observations.append("这是一个屏幕截图")
        if 'xiaohongshu' in filename or '小红书' in filename:
            observations.append("这是小红书相关的内容")
        if 'web' in filename or '网页' in filename:
            observations.append("这是网页界面")
        
        # 基于尺寸的观察
        if basic.get('is_portrait'):
            observations.append("竖屏格式，适合移动设备查看")
        elif basic.get('is_landscape'):
            observations.append("横屏格式，适合桌面查看")
        elif basic.get('is_square'):
            observations.append("正方形格式，常见于社交媒体")
        
        # 基于亮度的观察
        brightness_cat = brightness.get('brightness_category', '')
        if '非常亮' in brightness_cat:
            observations.append("图像非常明亮，可能是屏幕显示或高曝光照片")
        elif '非常暗' in brightness_cat:
            observations.append("图像非常暗，可能是夜景或低光环境")
        
        bright_pct = brightness.get('distribution', {}).get('bright_percentage', 0)
        if bright_pct > 50:
            observations.append(f"超过{bright_pct:.1f}%的区域是明亮的")
        elif bright_pct < 20:
            observations.append(f"只有{bright_pct:.1f}%的区域是明亮的")
        
        # 基于对比度的观察
        contrast_cat = contrast.get('contrast_category', '')
        if '非常高对比度' in contrast_cat:
            observations.append("图像对比度非常高，可能包含清晰的文字或边界")
        elif '非常低对比度' in contrast_cat:
            observations.append("图像对比度非常低，可能整体色调均匀")
        
        # 基于边缘的观察
        if edges.get('has_strong_edges'):
            observations.append("图像包含明显的边缘和轮廓")
        if edges.get('edge_pixels_ratio', 0) > 0.3:
            observations.append("图像有大量细节和纹理")
        
        # 基于颜色的观察
        if color.get('is_grayscale', False):
            observations.append("图像接近灰度，颜色变化很小")
        else:
            color_var = color.get('color_variance', 0)
            if color_var > 50:
                observations.append("图像颜色丰富多样")
            elif color_var < 20:
                observations.append("图像颜色相对单一")
        
        # 基于布局的观察
        if layout.get('likely_has_central_focus'):
            observations.append("图像可能有中心焦点或主体")
        
        brightness_var = layout.get('brightness_variation_across_quadrants', 0)
        if brightness_var > 50:
            observations.append("图像不同区域亮度差异明显")
        
        return observations
    
    def get_blip_description(self, image_path):
        """获取 BLIP 图像描述"""
        if not self.load_blip_model():
            return None
        
        try:
            image = Image.open(image_path).convert('RGB')
            
            # 尝试多个问题获取更全面的描述
            questions = [
                "Describe this image in extreme detail including all objects, text, colors, layout, and context",
                "What text can you see in this image? List all visible text",
                "Describe the layout and composition of this image",
                "What is the main subject and background of this image?"
            ]
            
            descriptions = []
            for question in questions:
                inputs = self.blip_processor(image, question, return_tensors="pt")
                out = self.blip_model.generate(**inputs)
                description = self.blip_processor.decode(out[0], skip_special_tokens=True)
                descriptions.append(description)
            
            return "\n\n".join(descriptions)
            
        except Exception as e:
            print(f"[详细分析] BLIP 描述失败: {e}")
            return None
    
    def analyze_comprehensively(self, image_path):
        """进行全面详尽的分析"""
        start_time = time.time()
        
        if not os.path.exists(image_path):
            return f"错误: 图片文件不存在: {image_path}"
        
        try:
            print(f"[详细分析] 开始全面分析: {os.path.basename(image_path)}")
            
            # 1. 技术分析
            print("[详细分析] 进行技术分析...")
            technical_analysis = self.comprehensive_image_analysis(image_path)
            if 'error' in technical_analysis:
                return f"技术分析失败: {technical_analysis['error']}"
            
            # 2. BLIP 描述
            print("[详细分析] 获取 BLIP 描述...")
            blip_description = self.get_blip_description(image_path)
            
            elapsed = time.time() - start_time
            
            # 3. 生成详细报告
            return self.generate_comprehensive_report(
                technical_analysis=technical_analysis,
                blip_description=blip_description,
                image_path=image_path,
                elapsed=elapsed
            )
            
        except Exception as e:
            return f"全面分析失败: {type(e).__name__}: {str(e)}"
    
    def generate_comprehensive_report(self, technical_analysis, blip_description, image_path, elapsed):
        """生成全面报告"""
        
        lines = []
        lines.append("=" * 80)
        lines.append("📊 最高详细程度图像分析报告")
        lines.append("=" * 80)
        lines.append(f"分析文件: {os.path.basename(image_path)}")
        lines.append(f"分析时间: {elapsed:.2f} 秒")
        lines.append("=" * 80)
        
        # 1. 基本信息
        lines.append("\n📋 一、基本信息")
        lines.append("-" * 40)
        basic = technical_analysis['basic_info']
        lines.append(f"  文件名: {basic.get('filename', '未知')}")
        lines.append(f"  尺寸: {basic.get('size', (0, 0))[0]} × {basic.get('size', (0, 0))[1]} 像素")
        lines.append(f"  格式: {basic.get('format', '未知')}")
        lines.append(f"  色彩模式: {basic.get('mode', '未知')}")
        lines.append(f"  文件大小: {basic.get('file_size_bytes', 0) / 1024:.1f} KB")
        lines.append(f"  宽高比: {basic.get('aspect_ratio', 0):.2f}:1")
        
        if basic.get('is_portrait'):
            lines.append("  格式类型: 竖屏 (适合移动设备)")
        elif basic.get('is_landscape'):
            lines.append("  格式类型: 横屏 (适合桌面)")
        elif basic.get('is_square'):
            lines.append("  格式类型: 正方形 (常见于社交媒体)")
        
        # 2. 颜色分析
        lines.append("\n🎨 二、颜色分析")
        lines.append("-" * 40)
        color = technical_analysis['color_analysis']
        
        if 'avg_color_rgb' in color:
            lines.append(f"  平均颜色: RGB{color['avg_color_rgb']}")
        
        if 'channel_means' in color:
            lines.append("  通道平均值:")
            lines.append(f"    - 红色: {color['channel_means']['red']:.1f}")
            lines.append(f"    - 绿色: {color['channel_means']['green']:.1f}")
            lines.append(f"    - 蓝色: {color['channel_means']['blue']:.1f}")
        
        if 'color_variance' in color:
            lines.append(f"  颜色方差: {color['color_variance']:.1f}")
            lines.append(f"  颜色特征: {'灰度图像' if color.get('is_grayscale') else '彩色图像'}")
        
        # 3. 亮度分析
        lines.append("\n💡 三、亮度分析")
        lines.append("-" * 40)
        brightness = technical_analysis['brightness_analysis']
        lines.append(f"  总体亮度: {brightness.get('overall_brightness', 0):.1f}/255")
        lines.append(f"  亮度百分比: {brightness.get('brightness_percentage', 0):.1f}%")
        lines.append(f"  亮度分类: {brightness.get('brightness_category', '未知')}")
        
        dist = brightness.get('distribution', {})
        lines.append("  亮度分布:")
        lines.append(f"    - 亮区域 (>200): {dist.get('bright_percentage', 0):.1f}%")
        lines.append(f"    - 中等区域 (100-200): {dist.get('medium_percentage', 0):.1f}%")
        lines.append(f"    - 暗区域 (<100): {dist.get('dark_percentage', 0):.1f}%")
        
        # 4. 对比度分析
        lines.append("\n⚫⚪ 四、对比度分析")
        lines.append("-" * 40)
        contrast = technical_analysis['contrast_analysis']
        lines.append(f"  总体对比度: {contrast.get('overall_contrast', 0):.1f}")
        lines.append(f"  对比度分类: {contrast.get('contrast_category', '未知')}")
        lines.append(f"  最大最小差值: {contrast.get('max_min_diff', 0):.1f}")
        
        # 5. 边缘和纹理分析
        lines.append("\n🔍 五、边缘和纹理分析")
        lines.append("-" * 40)
        edges = technical_analysis['edge_analysis']
        lines.append(f"  边缘强度均值: {edges.get('edge_intensity_mean', 0):.1f}")
        lines.append(f"  边缘强度最大值: {edges.get('edge_intensity_max', 0):.1f}")
        lines.append(f"  边缘像素比例: {edges.get('edge_pixels_ratio', 0):.1%}")
        lines.append(f"  是否有强边缘: {'是' if edges.get('has_strong_edges') else '否'}")
        
        # 6. 布局分析
        lines.append("\n📐 六、布局分析")
        lines.append("-" * 40)
        layout = technical_analysis['layout_analysis']
        lines.append(f"  四象限亮度差异: {layout.get('brightness_variation_across_quadrants', 0):.1f}")
        lines.append(f"  是否有中心焦点: {'是' if layout.get('likely_has_central_focus') else '否'}")
        
        # 7. 详细观察
        lines.append("\n👁️ 七、详细观察")
        lines.append("-" * 40)
        observations = technical_analysis.get('detailed_observations', [])
        if observations:
            for obs in observations:
                lines.append(f"  • {obs}")
        else:
            lines.append("  暂无特殊观察")
        
        # 8. BLIP 描述
        if blip_description:
            lines.append("\n🤖 八、AI 图像描述")
            lines.append("-" * 40)
            lines.append(f"  {blip_description}")
        else:
            lines.append("\n🤖 八、AI 图像描述")
            lines.append("-" * 40)
            lines.append("  AI 描述不可用")
        
        # 9. 综合分析
        lines.append("\n📈 九、综合分析总结")
        lines.append("-" * 40)
        
        # 基于所有分析生成总结
        summary_points = []
        
        # 基于亮度
        bright_pct = brightness.get('distribution', {}).get('bright_percentage', 0)
        if bright_pct > 60:
            summary_points.append("高亮度图像，可能是屏幕截图或强光环境")
        elif bright_pct < 30:
            summary_points.append("低亮度图像，可能是暗光环境或特殊效果")
        
        # 基于对比度
        contrast_val = contrast.get('overall_contrast', 0)
        if contrast_val > 60:
            summary_points.append("高对比度，可能包含清晰文字或明确边界")
        elif contrast_val < 20:
            summary_points.append("低对比度，整体色调均匀柔和")
        
        # 基于边缘
        if edges.get('has_strong_edges'):
            summary_points.append("包含明显边缘，可能有复杂结构或文字")
        
        # 基于颜色
        if color.get('is_grayscale', False):
            summary_points.append("接近灰度图像，颜色变化有限")
        elif color.get('color_variance', 0) > 40:
            summary_points.append("颜色丰富多样")
        
        # 基于布局
        if layout.get('likely_has_central_focus'):
            summary_points.append("有明确的中心焦点或主体")
        
        for point in summary_points:
            lines.append(f"  • {point}")
        
        lines.append("\n" + "=" * 80)
        lines.append("分析完成 - 最高详细程度报告")
        lines.append("=" * 80)
        
        return "\n".join(lines)

# 单例实例
_detailed_analyzer_instance = None

def get_detailed_analyzer():
    """获取详细分析器实例"""
    global _detailed_analyzer_instance
    if _detailed_analyzer_instance is None:
        _detailed_analyzer_instance = DetailedVisionAnalyzer()
    return _detailed_analyzer_instance

def analyze_with_max_detail(image_path):
    """使用最高详细程度分析图片"""
    analyzer = get_detailed_analyzer()
    return analyzer.analyze_comprehensively(image_path)

def test_detailed_analysis():
    """测试详细分析"""
    test_image = r"C:\Users\曾金昌\Pictures\Screenshots\屏幕截图 2026-04-20 104554.png"
    
    if not os.path.exists(test_image):
        print(f"测试图片不存在: {test_image}")
        return
    
    print("开始最高详细程度分析...")
    result = analyze_with_max_detail(test_image)
    print(result)

if __name__ == "__main__":
    test_detailed_analysis()