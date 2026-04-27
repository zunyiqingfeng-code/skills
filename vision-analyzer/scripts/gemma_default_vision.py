#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gemma 默认视觉分析器
使用 BLIP 进行图像描述 + Gemma 进行智能分析
"""

import os
import sys
import time
import numpy as np
from PIL import Image
from pathlib import Path

class GemmaDefaultVision:
    """使用 Gemma 作为默认本地视觉分析器"""
    
    def __init__(self):
        self.blip_loaded = False
        self.gemma_loaded = False
        self.blip_processor = None
        self.blip_model = None
        self.gemma_tokenizer = None
        self.gemma_model = None
        
    def load_blip_model(self):
        """加载 BLIP 图像描述模型"""
        if self.blip_loaded:
            return True
            
        try:
            print("[GemmaVision] 加载 BLIP 图像描述模型...")
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            model_name = "Salesforce/blip-image-captioning-base"
            self.blip_processor = BlipProcessor.from_pretrained(model_name)
            self.blip_model = BlipForConditionalGeneration.from_pretrained(model_name)
            self.blip_loaded = True
            
            print("[GemmaVision] BLIP 模型加载成功")
            return True
            
        except Exception as e:
            print(f"[GemmaVision] BLIP 模型加载失败: {e}")
            return False
    
    def load_gemma_model(self):
        """加载 Gemma 语言模型"""
        if self.gemma_loaded:
            return True
            
        try:
            print("[GemmaVision] 加载 Gemma 模型...")
            from transformers import AutoTokenizer, AutoModelForCausalLM
            import torch
            
            # 使用较小的 Gemma-2b 模型以节省内存
            model_name = "google/gemma-2b"
            
            print(f"[GemmaVision] 正在加载 {model_name}...")
            self.gemma_tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.gemma_model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            self.gemma_loaded = True
            print("[GemmaVision] Gemma 模型加载成功")
            return True
            
        except Exception as e:
            print(f"[GemmaVision] Gemma 模型加载失败: {e}")
            print("[GemmaVision] 将使用简化版分析")
            return False
    
    def get_image_description(self, image_path):
        """使用 BLIP 获取图像描述"""
        if not self.load_blip_model():
            return None
        
        try:
            image = Image.open(image_path).convert('RGB')
            
            # 无条件图像描述
            inputs = self.blip_processor(image, return_tensors="pt")
            out = self.blip_model.generate(**inputs)
            description = self.blip_processor.decode(out[0], skip_special_tokens=True)
            
            return description
            
        except Exception as e:
            print(f"[GemmaVision] 图像描述失败: {e}")
            return None
    
    def analyze_with_gemma(self, image_description, question):
        """使用 Gemma 分析图像描述"""
        if not self.load_gemma_model():
            return None
        
        try:
            import torch
            
            # 构建提示词
            prompt = f"""请分析以下图像描述并回答问题。

图像描述: {image_description}

问题: {question}

请提供详细的分析:"""
            
            # 使用 Gemma 生成回答
            inputs = self.gemma_tokenizer(prompt, return_tensors="pt")
            
            if torch.cuda.is_available():
                inputs = {k: v.cuda() for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.gemma_model.generate(
                    **inputs,
                    max_new_tokens=500,
                    temperature=0.7,
                    do_sample=True
                )
            
            response = self.gemma_tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 提取 Gemma 的回答部分
            if "请提供详细的分析:" in response:
                response = response.split("请提供详细的分析:")[-1].strip()
            
            return response
            
        except Exception as e:
            print(f"[GemmaVision] Gemma 分析失败: {e}")
            return None
    
    def basic_image_analysis(self, image_path):
        """基础图像分析"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            info = {
                'filename': os.path.basename(image_path),
                'size': img.size,
                'format': img.format,
                'mode': img.mode,
            }
            
            # 颜色和亮度分析
            if len(img_array.shape) == 3:
                avg_color = np.mean(img_array, axis=(0, 1))
                info['avg_color'] = avg_color.astype(int).tolist()
                info['brightness'] = float(img_array.mean())
                info['is_grayscale'] = img_array.std(axis=2).mean() < 20
            else:
                info['avg_color'] = [int(img_array.mean())] * 3
                info['brightness'] = float(img_array.mean())
                info['is_grayscale'] = True
            
            return info
            
        except Exception as e:
            return {'error': str(e)}
    
    def infer_content(self, image_path, basic_info):
        """推断内容类型"""
        inferences = []
        filename = basic_info.get('filename', '').lower()
        
        # 从文件名推断
        if 'xiaohongshu' in filename or '小红书' in filename:
            inferences.append('小红书社交媒体内容')
        if 'web' in filename or '网页' in filename:
            inferences.append('网页界面')
        if 'screenshot' in filename or '截图' in filename:
            inferences.append('屏幕截图')
        
        # 从图像特征推断
        if basic_info.get('is_grayscale', False):
            inferences.append('灰度图像，可能包含文字')
        
        brightness = basic_info.get('brightness', 0)
        if brightness > 200:
            inferences.append('高亮度，可能是屏幕显示')
        elif brightness < 50:
            inferences.append('低亮度图像')
        
        return inferences
    
    def analyze(self, image_path, question="描述这张图片", lang="zh", detail_level="normal"):
        """主分析函数"""
        start_time = time.time()
        
        if not os.path.exists(image_path):
            return f"错误: 图片文件不存在: {image_path}"
        
        try:
            # 基础分析
            basic_info = self.basic_image_analysis(image_path)
            if 'error' in basic_info:
                return f"基础分析失败: {basic_info['error']}"
            
            inferences = self.infer_content(image_path, basic_info)
            
            # 根据详细程度决定是否使用 Gemma
            gemma_analysis = ""
            if detail_level in ['detailed', 'comprehensive']:
                # 先获取图像描述
                image_description = self.get_image_description(image_path)
                
                if image_description:
                    print(f"[GemmaVision] 图像描述: {image_description[:100]}...")
                    
                    # 使用 Gemma 进行分析
                    if lang == 'en':
                        gemma_question = "Analyze this image description and provide insights"
                    else:
                        gemma_question = "分析这个图像描述并提供见解"
                    
                    gemma_analysis = self.analyze_with_gemma(image_description, gemma_question)
            
            elapsed = time.time() - start_time
            
            # 构建响应
            return self.format_response(
                basic_info=basic_info,
                inferences=inferences,
                gemma_analysis=gemma_analysis,
                question=question,
                lang=lang,
                detail_level=detail_level,
                elapsed=elapsed
            )
            
        except Exception as e:
            return f"分析错误: {type(e).__name__}: {str(e)}"
    
    def format_response(self, basic_info, inferences, gemma_analysis, 
                       question, lang, detail_level, elapsed):
        """格式化响应"""
        
        if lang == 'en':
            lines = []
            lines.append(f"[Gemma Vision Analysis] (Time: {elapsed:.1f}s | Detail: {detail_level})")
            lines.append("-" * 60)
            
            lines.append("📷 Basic Information:")
            lines.append(f"  File: {basic_info.get('filename', 'Unknown')}")
            lines.append(f"  Size: {basic_info.get('size', (0, 0))[0]}×{basic_info.get('size', (0, 0))[1]} pixels")
            lines.append(f"  Format: {basic_info.get('format', 'Unknown')}")
            
            if 'brightness' in basic_info:
                bright_pct = (basic_info['brightness'] / 255) * 100
                lines.append(f"  Brightness: {bright_pct:.1f}%")
            
            if inferences:
                lines.append("\n🔍 Content Analysis:")
                for inference in inferences:
                    lines.append(f"  • {inference}")
            
            if gemma_analysis and detail_level in ['detailed', 'comprehensive']:
                lines.append("\n🤖 Gemma AI Analysis:")
                lines.append(f"  {gemma_analysis}")
            elif detail_level in ['detailed', 'comprehensive'] and not gemma_analysis:
                lines.append("\n🤖 Note: Gemma analysis not available (model loading failed)")
            
            lines.append("-" * 60)
            
        else:  # 中文
            lines = []
            lines.append(f"[Gemma 视觉分析] (耗时: {elapsed:.1f}秒 | 详细程度: {detail_level})")
            lines.append("-" * 60)
            
            lines.append("📷 基本信息:")
            lines.append(f"  文件: {basic_info.get('filename', '未知')}")
            lines.append(f"  尺寸: {basic_info.get('size', (0, 0))[0]}×{basic_info.get('size', (0, 0))[1]} 像素")
            lines.append(f"  格式: {basic_info.get('format', '未知')}")
            
            if 'brightness' in basic_info:
                bright_pct = (basic_info['brightness'] / 255) * 100
                lines.append(f"  亮度: {bright_pct:.1f}%")
            
            if inferences:
                lines.append("\n🔍 内容分析:")
                for inference in inferences:
                    lines.append(f"  • {inference}")
            
            if gemma_analysis and detail_level in ['detailed', 'comprehensive']:
                lines.append("\n🤖 Gemma AI 分析:")
                lines.append(f"  {gemma_analysis}")
            elif detail_level in ['detailed', 'comprehensive'] and not gemma_analysis:
                lines.append("\n🤖 提示: Gemma 分析不可用（模型加载失败）")
            
            lines.append("-" * 60)
        
        return "\n".join(lines)

# 单例实例
_gemma_default_instance = None

def get_gemma_default_vision():
    """获取单例实例"""
    global _gemma_default_instance
    if _gemma_default_instance is None:
        _gemma_default_instance = GemmaDefaultVision()
    return _gemma_default_instance

def analyze_with_gemma_default(image_path, question="描述这张图片", lang="zh", detail_level="normal"):
    """便捷函数"""
    analyzer = get_gemma_default_vision()
    return analyzer.analyze(image_path, question, lang, detail_level)

def test_gemma_default():
    """测试函数"""
    test_image = r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg"
    
    if not os.path.exists(test_image):
        print(f"测试图片不存在: {test_image}")
        return
    
    print("测试 Gemma 默认视觉分析器...")
    
    analyzer = get_gemma_default_vision()
    
    # 测试中文分析
    print(f"\n{'='*60}")
    print("详细程度: detailed (中文)")
    print(f"{'='*60}")
    
    result = analyzer.analyze(test_image, "这是什么类型的图片？", "zh", "detailed")
    print(result)
    
    # 测试英文分析
    print(f"\n{'='*60}")
    print("Detail Level: detailed (English)")
    print(f"{'='*60}")
    
    result = analyzer.analyze(test_image, "What type of image is this?", "en", "detailed")
    print(result)

if __name__ == "__main__":
    test_gemma_default()