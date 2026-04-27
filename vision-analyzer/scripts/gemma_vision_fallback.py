#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gemma Vision Fallback - Local vision analysis using available models
Uses BLIP for image captioning and can integrate with text models like Gemma
"""

import os
import sys
import time
import base64
import io
from pathlib import Path
from typing import Dict, Any, Optional, List
from PIL import Image
import numpy as np

class GemmaVisionFallback:
    """Local vision analysis using available models"""
    
    def __init__(self):
        self.blip_processor = None
        self.blip_model = None
        self.blip_loaded = False
        self.vit_processor = None
        self.vit_model = None
        self.vit_loaded = False
        
    def load_blip_model(self):
        """Load BLIP image captioning model"""
        if self.blip_loaded:
            return True
            
        try:
            print("[GemmaVision] Loading BLIP model...")
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            model_name = "Salesforce/blip-image-captioning-base"
            self.blip_processor = BlipProcessor.from_pretrained(model_name)
            self.blip_model = BlipForConditionalGeneration.from_pretrained(model_name)
            self.blip_loaded = True
            
            print("[GemmaVision] BLIP model loaded successfully")
            return True
            
        except Exception as e:
            print(f"[GemmaVision] Failed to load BLIP model: {e}")
            return False
    
    def load_vit_gpt2_model(self):
        """Load ViT-GPT2 model (alternative)"""
        if self.vit_loaded:
            return True
            
        try:
            print("[GemmaVision] Loading ViT-GPT2 model...")
            from transformers import VisionEncoderDecoderModel, ViTImageProcessor, AutoTokenizer
            
            model_name = "nlpconnect/vit-gpt2-image-captioning"
            self.vit_model = VisionEncoderDecoderModel.from_pretrained(model_name)
            self.vit_processor = ViTImageProcessor.from_pretrained(model_name)
            self.vit_tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.vit_loaded = True
            
            print("[GemmaVision] ViT-GPT2 model loaded successfully")
            return True
            
        except Exception as e:
            print(f"[GemmaVision] Failed to load ViT-GPT2 model: {e}")
            return False
    
    def analyze_image_with_blip(self, image_path: str, question: str = None) -> str:
        """Analyze image using BLIP model"""
        if not self.load_blip_model():
            return "BLIP model not available"
        
        try:
            # Open image
            image = Image.open(image_path).convert('RGB')
            
            if question:
                # Conditional image captioning
                inputs = self.blip_processor(image, question, return_tensors="pt")
            else:
                # Unconditional image captioning
                inputs = self.blip_processor(image, return_tensors="pt")
            
            # Generate caption
            out = self.blip_model.generate(**inputs)
            caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
            
            return caption
            
        except Exception as e:
            return f"BLIP analysis failed: {str(e)}"
    
    def analyze_image_with_vit_gpt2(self, image_path: str) -> str:
        """Analyze image using ViT-GPT2 model"""
        if not self.load_vit_gpt2_model():
            return "ViT-GPT2 model not available"
        
        try:
            import torch
            
            # Open image
            image = Image.open(image_path).convert('RGB')
            
            # Preprocess
            pixel_values = self.vit_processor(images=image, return_tensors="pt").pixel_values
            
            # Generate caption
            output_ids = self.vit_model.generate(pixel_values, max_length=50, num_beams=4)
            caption = self.vit_tokenizer.decode(output_ids[0], skip_special_tokens=True)
            
            return caption
            
        except Exception as e:
            return f"ViT-GPT2 analysis failed: {str(e)}"
    
    def basic_image_analysis(self, image_path: str) -> Dict[str, Any]:
        """Basic image analysis without deep learning"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            # Basic info
            info = {
                'size': img.size,
                'format': img.format,
                'mode': img.mode,
                'filename': os.path.basename(image_path)
            }
            
            # Color analysis
            if len(img_array.shape) == 3:  # RGB image
                avg_color = np.mean(img_array, axis=(0, 1))
                info['avg_color'] = avg_color.astype(int).tolist()
                
                # Brightness analysis
                brightness = img_array.mean(axis=2).mean()
                info['brightness'] = float(brightness)
                
                # Check if it's mostly grayscale
                color_variance = img_array.std(axis=2).mean()
                info['is_grayscale'] = color_variance < 20
            else:  # Grayscale image
                info['avg_color'] = [int(img_array.mean())] * 3
                info['brightness'] = float(img_array.mean())
                info['is_grayscale'] = True
            
            return info
            
        except Exception as e:
            return {'error': str(e)}
    
    def infer_content_type(self, image_path: str, basic_info: Dict[str, Any]) -> List[str]:
        """Infer content type based on filename and image characteristics"""
        inferences = []
        filename = os.path.basename(image_path).lower()
        
        # From filename
        if 'xiaohongshu' in filename or '小红书' in filename:
            inferences.append('Xiaohongshu (Little Red Book) social media screenshot')
        if 'web' in filename or '网页' in filename:
            inferences.append('Web page interface')
        if 'screenshot' in filename or '截图' in filename:
            inferences.append('Screen capture')
        
        # From image characteristics
        if basic_info.get('is_grayscale', False):
            inferences.append('Grayscale image, likely contains text')
        
        brightness = basic_info.get('brightness', 0)
        if brightness > 200:
            inferences.append('High brightness, likely screen display')
        elif brightness < 50:
            inferences.append('Low brightness image')
        
        # Check aspect ratio
        width, height = basic_info.get('size', (1, 1))
        aspect_ratio = width / height
        if 0.9 < aspect_ratio < 1.1:
            inferences.append('Square aspect ratio')
        elif aspect_ratio > 1.5:
            inferences.append('Wide aspect ratio')
        elif aspect_ratio < 0.67:
            inferences.append('Tall aspect ratio')
        
        return inferences
    
    def analyze_image(self, image_path: str, question: str = "Describe this image", 
                     lang: str = "en", detail_level: str = "normal") -> str:
        """Main analysis function"""
        start_time = time.time()
        
        if not os.path.exists(image_path):
            return f"Image file not found: {image_path}"
        
        try:
            # Basic analysis
            basic_info = self.basic_image_analysis(image_path)
            if 'error' in basic_info:
                return f"Basic analysis failed: {basic_info['error']}"
            
            # Get inferences
            inferences = self.infer_content_type(image_path, basic_info)
            
            # Try to get detailed description from models
            detailed_description = ""
            
            if detail_level in ['detailed', 'comprehensive']:
                # Try BLIP first
                blip_result = self.analyze_image_with_blip(image_path, question)
                if blip_result and not blip_result.startswith("BLIP"):
                    detailed_description = blip_result
                else:
                    # Try ViT-GPT2
                    vit_result = self.analyze_image_with_vit_gpt2(image_path)
                    if vit_result and not vit_result.startswith("ViT-GPT2"):
                        detailed_description = vit_result
            
            elapsed = time.time() - start_time
            
            # Build response
            response = self._build_response(
                image_path=image_path,
                basic_info=basic_info,
                inferences=inferences,
                detailed_description=detailed_description,
                question=question,
                lang=lang,
                detail_level=detail_level,
                elapsed=elapsed
            )
            
            return response
            
        except Exception as e:
            return f"Analysis failed: {type(e).__name__}: {str(e)}"
    
    def _build_response(self, image_path: str, basic_info: Dict[str, Any], 
                       inferences: List[str], detailed_description: str,
                       question: str, lang: str, detail_level: str, elapsed: float) -> str:
        """Build formatted response"""
        
        # Language-specific templates
        templates = {
            'en': {
                'title': 'Local Vision Analysis',
                'basic_info': 'Basic Information',
                'inferences': 'Content Inferences',
                'detailed': 'Detailed Analysis',
                'filename': 'Filename',
                'size': 'Size',
                'format': 'Format',
                'brightness': 'Brightness',
                'question': 'Question',
                'answer': 'Answer'
            },
            'zh': {
                'title': '本地视觉分析',
                'basic_info': '基本信息',
                'inferences': '内容推断',
                'detailed': '详细分析',
                'filename': '文件名',
                'size': '尺寸',
                'format': '格式',
                'brightness': '亮度',
                'question': '问题',
                'answer': '回答'
            }
        }
        
        template = templates.get(lang, templates['en'])
        
        lines = []
        lines.append(f"[{template['title']}] (Time: {elapsed:.1f}s | Detail: {detail_level})")
        lines.append("-" * 60)
        
        # Basic info
        lines.append(f"📷 {template['basic_info']}:")
        lines.append(f"  {template['filename']}: {basic_info.get('filename', 'Unknown')}")
        lines.append(f"  {template['size']}: {basic_info.get('size', (0, 0))[0]}×{basic_info.get('size', (0, 0))[1]} pixels")
        lines.append(f"  {template['format']}: {basic_info.get('format', 'Unknown')}")
        
        if 'brightness' in basic_info:
            lines.append(f"  {template['brightness']}: {basic_info['brightness']:.1f}/255")
        
        # Inferences
        if inferences:
            lines.append(f"\n🔍 {template['inferences']}:")
            for inference in inferences:
                lines.append(f"  • {inference}")
        
        # Detailed analysis
        if detailed_description and detail_level in ['detailed', 'comprehensive']:
            lines.append(f"\n📝 {template['detailed']}:")
            if question and question != "Describe this image":
                lines.append(f"  {template['question']}: {question}")
                lines.append(f"  {template['answer']}: {detailed_description}")
            else:
                lines.append(f"  {detailed_description}")
        
        lines.append("-" * 60)
        
        return "\n".join(lines)

# Singleton instance
_gemma_vision_instance = None

def get_gemma_vision_fallback():
    """Get singleton instance"""
    global _gemma_vision_instance
    if _gemma_vision_instance is None:
        _gemma_vision_instance = GemmaVisionFallback()
    return _gemma_vision_instance

def analyze_with_gemma_fallback(image_path: str, question: str = "Describe this image", 
                               lang: str = "en", detail_level: str = "normal") -> str:
    """Convenience function"""
    fallback = get_gemma_vision_fallback()
    return fallback.analyze_image(image_path, question, lang, detail_level)

def test_gemma_fallback():
    """Test function"""
    test_image = r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg"
    
    if not os.path.exists(test_image):
        print(f"Test image not found: {test_image}")
        return
    
    print("Testing Gemma Vision Fallback...")
    
    fallback = get_gemma_vision_fallback()
    
    # Test with different detail levels
    for detail in ['normal', 'detailed']:
        print(f"\n{'='*60}")
        print(f"Detail Level: {detail}")
        print(f"{'='*60}")
        
        result = fallback.analyze_image(test_image, "What is in this image?", "en", detail)
        print(result)

if __name__ == "__main__":
    test_gemma_fallback()