#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
本地视觉分析兜底模块
当主 API 不可用时提供基本分析功能
"""

import os
import sys
import time
import numpy as np
from PIL import Image
import colorsys
from pathlib import Path

try:
    import torch
    import torchvision.transforms as transforms
    import torchvision.models as models
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

class LocalVisionFallback:
    """本地视觉分析兜底"""
    
    def __init__(self):
        self.model = None
        self.classes = None
        self.model_loaded = False
        
    def load_model_if_needed(self):
        """按需加载模型"""
        if not TORCH_AVAILABLE or self.model_loaded:
            return False
            
        try:
            print("[本地兜底] 加载 ResNet18 模型...")
            self.model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
            self.model.eval()
            
            # 下载 ImageNet 类别
            import urllib.request
            import ssl
            ssl._create_default_https_context = ssl._create_unverified_context
            
            url = 'https://raw.githubusercontent.com/pytorch/hub/master/imagenet_classes.txt'
            cache_dir = Path.home() / ".cache" / "vision_analyzer"
            cache_dir.mkdir(parents=True, exist_ok=True)
            cache_file = cache_dir / "imagenet_classes.txt"
            
            if not cache_file.exists():
                print("[本地兜底] 下载类别文件...")
                urllib.request.urlretrieve(url, cache_file)
            
            with open(cache_file, 'r', encoding='utf-8') as f:
                self.classes = [s.strip() for s in f.readlines()]
            
            self.model_loaded = True
            print(f"[本地兜底] 模型加载完成，{len(self.classes)} 个类别")
            return True
        except Exception as e:
            print(f"[本地兜底] 模型加载失败: {e}")
            return False
    
    def analyze_image(self, image_path, question="请描述图片内容", lang="zh", detail_level="normal"):
        """分析图片 - 主接口"""
        start_time = time.time()
        
        try:
            # 基础分析
            basic_results = self._analyze_basic(image_path)
            
            # 模型分析（如果需要）
            model_results = {}
            if detail_level in ['detailed', 'comprehensive'] and TORCH_AVAILABLE:
                if self.load_model_if_needed():
                    model_results = self._analyze_with_model(image_path)
            
            # 推断内容
            inferences = self._infer_content(basic_results, model_results, image_path)
            
            elapsed = time.time() - start_time
            
            # 构建回答
            answer = self._build_answer(basic_results, model_results, inferences, 
                                       question, lang, detail_level, elapsed)
            
            return answer
            
        except Exception as e:
            return f"[本地兜底分析失败] {type(e).__name__}: {e}"
    
    def _analyze_basic(self, image_path):
        """基础图像分析"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            # 基本信息
            info = {
                'size': img.size,
                'format': img.format,
                'mode': img.mode,
            }
            
            # 颜色特征分析
            avg_color = np.mean(img_array, axis=(0, 1))
            
            # 转换为 HSV 分析色调
            hsv_img = np.array([colorsys.rgb_to_hsv(r/255, g/255, b/255) 
                               for r, g, b in img_array.reshape(-1, 3)])
            
            avg_hue = np.mean(hsv_img[:, 0]) * 360
            avg_saturation = np.mean(hsv_img[:, 1]) * 100
            avg_value = np.mean(hsv_img[:, 2]) * 100
            
            # 亮度分布
            brightness = img_array.mean(axis=2)
            bright_pixels = (brightness > 200).sum()
            dark_pixels = (brightness < 50).sum()
            total_pixels = img.size[0] * img.size[1]
            
            # 对比度
            contrast = img_array.std(axis=2).mean()
            
            color_info = {
                'avg_color_rgb': avg_color.astype(int).tolist(),
                'avg_hue': avg_hue,
                'avg_saturation': avg_saturation,
                'avg_brightness': avg_value,
                'bright_pixels_ratio': bright_pixels / total_pixels,
                'dark_pixels_ratio': dark_pixels / total_pixels,
                'contrast': contrast
            }
            
            return {'basic_info': info, 'color_analysis': color_info}
            
        except Exception as e:
            return {'error': str(e)}
    
    def _analyze_with_model(self, image_path):
        """使用深度学习模型分析"""
        if not self.model_loaded:
            return {}
            
        try:
            # 预处理
            preprocess = transforms.Compose([
                transforms.Resize(256),
                transforms.CenterCrop(224),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
            
            input_image = Image.open(image_path).convert('RGB')
            input_tensor = preprocess(input_image)
            input_batch = input_tensor.unsqueeze(0)
            
            with torch.no_grad():
                output = self.model(input_batch)
            
            # 获取 top 5 预测
            probabilities = torch.nn.functional.softmax(output[0], dim=0)
            top5_prob, top5_catid = torch.topk(probabilities, 5)
            
            predictions = []
            for i in range(top5_prob.size(0)):
                predictions.append({
                    'category': self.classes[top5_catid[i]],
                    'confidence': float(top5_prob[i].item())
                })
            
            return {'predictions': predictions}
            
        except Exception as e:
            print(f"[本地兜底] 模型分析失败: {e}")
            return {}
    
    def _infer_content(self, basic_results, model_results, image_path):
        """根据分析结果推断内容"""
        inferences = []
        
        # 从文件名推断
        filename = os.path.basename(image_path)
        if '小红书' in filename:
            inferences.append('小红书社交媒体截图')
        if '网页版' in filename:
            inferences.append('网页界面截图')
        if '截图' in filename or 'screenshot' in filename.lower():
            inferences.append('屏幕截图')
        
        # 从颜色特征推断
        color_info = basic_results.get('color_analysis', {})
        avg_saturation = color_info.get('avg_saturation', 0)
        avg_brightness = color_info.get('avg_brightness', 0)
        bright_ratio = color_info.get('bright_pixels_ratio', 0)
        contrast = color_info.get('contrast', 0)
        
        if avg_saturation < 20:
            inferences.append('低饱和度，可能包含大量文字')
        if avg_brightness > 70:
            inferences.append('高亮度，可能是电子屏幕显示')
        if bright_ratio > 0.3:
            inferences.append('大量白色/亮色区域')
        if contrast < 10:
            inferences.append('低对比度，颜色变化平缓')
        
        # 从模型预测推断
        predictions = model_results.get('predictions', [])
        if predictions:
            top_category = predictions[0]['category'].lower()
            if any(word in top_category for word in ['screen', 'monitor', 'display', 'computer', 'laptop']):
                inferences.append('电子设备界面')
            elif any(word in top_category for word in ['phone', 'mobile', 'cellphone']):
                inferences.append('手机相关界面')
            elif any(word in top_category for word in ['text', 'document', 'paper', 'book']):
                inferences.append('文字/文档内容')
            elif any(word in top_category for word in ['web', 'browser', 'internet']):
                inferences.append('网页内容')
        
        return inferences
    
    def _build_answer(self, basic_results, model_results, inferences, 
                     question, lang, detail_level, elapsed):
        """构建回答"""
        
        # 语言映射
        lang_titles = {
            'zh': '本地视觉分析结果',
            'en': 'Local Vision Analysis Result',
            'ja': 'ローカル視覚分析結果',
            'ko': '로컬 시각 분석 결과',
        }
        
        title = lang_titles.get(lang, lang_titles['zh'])
        
        # 构建回答内容
        lines = []
        lines.append(f"[{title}] (耗时{elapsed:.1f}秒 | 详细程度: {detail_level})")
        lines.append("-" * 60)
        
        # 回答用户问题
        if "描述" in question or "describe" in question.lower():
            if inferences:
                lines.append("📝 图片描述:")
                lines.append(f"  这是一张{inferences[0]}。")
                if len(inferences) > 1:
                    for inference in inferences[1:]:
                        lines.append(f"  {inference}")
            else:
                lines.append("📝 根据分析，这是一张普通图片。")
        
        # 详细分析结果
        if detail_level in ['detailed', 'comprehensive']:
            lines.append("\n🔍 详细分析:")
            
            # 基本信息
            basic_info = basic_results.get('basic_info', {})
            lines.append(f"  尺寸: {basic_info.get('size', (0, 0))[0]}×{basic_info.get('size', (0, 0))[1]} 像素")
            
            # 颜色分析
            color_info = basic_results.get('color_analysis', {})
            lines.append(f"  颜色特征: 平均亮度 {color_info.get('avg_brightness', 0):.1f}%，饱和度 {color_info.get('avg_saturation', 0):.1f}%")
            
            # 模型预测
            predictions = model_results.get('predictions', [])
            if predictions:
                lines.append(f"  模型识别: {predictions[0]['category']} ({predictions[0]['confidence']:.1%})")
        
        # 推断总结
        if inferences:
            lines.append("\n💡 推断总结:")
            for inference in inferences:
                lines.append(f"  • {inference}")
        
        lines.append("-" * 60)
        
        return "\n".join(lines)

# 单例实例
_local_fallback_instance = None

def get_local_fallback():
    """获取本地兜底分析器单例"""
    global _local_fallback_instance
    if _local_fallback_instance is None:
        _local_fallback_instance = LocalVisionFallback()
    return _local_fallback_instance

def analyze_with_fallback(image_path, question="请描述图片内容", lang="zh", detail_level="normal"):
    """使用本地兜底分析图片"""
    fallback = get_local_fallback()
    return fallback.analyze_image(image_path, question, lang, detail_level)

def test_fallback():
    """测试本地兜底功能"""
    test_image = r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg"
    
    if not os.path.exists(test_image):
        print(f"测试图片不存在: {test_image}")
        return
    
    print("测试本地视觉分析兜底...")
    
    fallback = get_local_fallback()
    
    # 测试不同详细程度
    for detail in ['normal', 'detailed']:
        print(f"\n{'='*60}")
        print(f"详细程度: {detail}")
        print(f"{'='*60}")
        
        result = fallback.analyze_image(test_image, "描述这张图片", "zh", detail)
        print(result)

if __name__ == "__main__":
    test_fallback()