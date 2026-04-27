#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Simple Vision Fallback - Uses only cached BLIP model for fast local analysis
"""

import os
import sys
import time
import numpy as np
from PIL import Image
from pathlib import Path

class SimpleVisionFallback:
    """Simple vision analysis using cached BLIP model"""
    
    def __init__(self):
        self.blip_processor = None
        self.blip_model = None
        self.model_loaded = False
        
    def load_model(self):
        """Load cached BLIP model"""
        if self.model_loaded:
            return True
            
        try:
            print("[SimpleVision] Loading cached BLIP model...")
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            # Use cached model
            model_name = "Salesforce/blip-image-captioning-base"
            self.blip_processor = BlipProcessor.from_pretrained(model_name, local_files_only=True)
            self.blip_model = BlipForConditionalGeneration.from_pretrained(model_name, local_files_only=True)
            self.model_loaded = True
            
            print("[SimpleVision] BLIP model loaded from cache")
            return True
            
        except Exception as e:
            print(f"[SimpleVision] Failed to load cached model: {e}")
            print("[SimpleVision] Will use basic analysis only")
            return False
    
    def analyze_with_blip(self, image_path: str, question: str = None) -> str:
        """Analyze image using BLIP"""
        if not self.model_loaded and not self.load_model():
            return None
        
        try:
            image = Image.open(image_path).convert('RGB')
            
            if question:
                inputs = self.blip_processor(image, question, return_tensors="pt")
            else:
                inputs = self.blip_processor(image, return_tensors="pt")
            
            out = self.blip_model.generate(**inputs)
            caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
            
            return caption
            
        except Exception as e:
            print(f"[SimpleVision] BLIP analysis failed: {e}")
            return None
    
    def basic_analysis(self, image_path: str) -> dict:
        """Basic image analysis"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            info = {
                'filename': os.path.basename(image_path),
                'size': img.size,
                'format': img.format,
                'mode': img.mode,
            }
            
            # Color analysis for RGB images
            if len(img_array.shape) == 3:
                avg_color = np.mean(img_array, axis=(0, 1))
                info['avg_color'] = avg_color.astype(int).tolist()
                
                # Brightness
                brightness = img_array.mean()
                info['brightness'] = float(brightness)
                
                # Check if mostly text (low color variance)
                color_variance = img_array.std(axis=2).mean()
                info['is_low_variance'] = color_variance < 15
            else:
                # Grayscale
                info['avg_color'] = [int(img_array.mean())] * 3
                info['brightness'] = float(img_array.mean())
                info['is_low_variance'] = True
            
            return info
            
        except Exception as e:
            return {'error': str(e)}
    
    def infer_content(self, image_path: str, basic_info: dict) -> list:
        """Infer content from filename and image characteristics"""
        inferences = []
        filename = basic_info.get('filename', '').lower()
        
        # From filename
        if 'xiaohongshu' in filename or '小红书' in filename:
            inferences.append('Xiaohongshu (Little Red Book) social media')
        if 'web' in filename or '网页' in filename:
            inferences.append('Web page or interface')
        if 'screenshot' in filename or '截图' in filename:
            inferences.append('Screen capture')
        
        # From image characteristics
        if basic_info.get('is_low_variance', False):
            inferences.append('Low color variance, likely contains text')
        
        brightness = basic_info.get('brightness', 0)
        if brightness > 200:
            inferences.append('High brightness, likely screen display')
        elif brightness < 50:
            inferences.append('Dark image')
        
        # Aspect ratio
        width, height = basic_info.get('size', (1, 1))
        if width > height * 1.5:
            inferences.append('Wide format')
        elif height > width * 1.5:
            inferences.append('Tall format')
        else:
            inferences.append('Square or near-square format')
        
        return inferences
    
    def analyze(self, image_path: str, question: str = "Describe this image", 
               lang: str = "en", detail_level: str = "normal") -> str:
        """Main analysis function"""
        start_time = time.time()
        
        if not os.path.exists(image_path):
            return f"Error: Image file not found: {image_path}"
        
        try:
            # Basic analysis
            basic_info = self.basic_analysis(image_path)
            if 'error' in basic_info:
                return f"Basic analysis failed: {basic_info['error']}"
            
            # Get inferences
            inferences = self.infer_content(image_path, basic_info)
            
            # Get detailed description if requested
            detailed_desc = ""
            if detail_level in ['detailed', 'comprehensive']:
                detailed_desc = self.analyze_with_blip(image_path, question)
            
            elapsed = time.time() - start_time
            
            # Build response
            return self.format_response(
                basic_info=basic_info,
                inferences=inferences,
                detailed_desc=detailed_desc,
                question=question,
                lang=lang,
                detail_level=detail_level,
                elapsed=elapsed
            )
            
        except Exception as e:
            return f"Analysis error: {type(e).__name__}: {str(e)}"
    
    def format_response(self, basic_info: dict, inferences: list, detailed_desc: str,
                       question: str, lang: str, detail_level: str, elapsed: float) -> str:
        """Format the response"""
        
        # English response (default)
        lines = []
        lines.append(f"[Local Vision Analysis] (Time: {elapsed:.1f}s | Detail: {detail_level})")
        lines.append("-" * 60)
        
        # Basic info
        lines.append("📷 Basic Information:")
        lines.append(f"  File: {basic_info.get('filename', 'Unknown')}")
        lines.append(f"  Size: {basic_info.get('size', (0, 0))[0]}×{basic_info.get('size', (0, 0))[1]} pixels")
        lines.append(f"  Format: {basic_info.get('format', 'Unknown')}")
        
        if 'brightness' in basic_info:
            bright_pct = (basic_info['brightness'] / 255) * 100
            lines.append(f"  Brightness: {bright_pct:.1f}%")
        
        # Inferences
        if inferences:
            lines.append("\n🔍 Content Analysis:")
            for inference in inferences:
                lines.append(f"  • {inference}")
        
        # Detailed description
        if detailed_desc and detail_level in ['detailed', 'comprehensive']:
            lines.append("\n📝 Detailed Description:")
            if question and question != "Describe this image":
                lines.append(f"  Q: {question}")
                lines.append(f"  A: {detailed_desc}")
            else:
                lines.append(f"  {detailed_desc}")
        elif detail_level in ['detailed', 'comprehensive'] and not detailed_desc:
            lines.append("\n📝 Note: Detailed model analysis not available (model not cached)")
        
        lines.append("-" * 60)
        
        return "\n".join(lines)

# Singleton
_simple_vision_instance = None

def get_simple_fallback():
    global _simple_vision_instance
    if _simple_vision_instance is None:
        _simple_vision_instance = SimpleVisionFallback()
    return _simple_vision_instance

def analyze_with_simple_fallback(image_path: str, question: str = "Describe this image", 
                                lang: str = "en", detail_level: str = "normal") -> str:
    fallback = get_simple_fallback()
    return fallback.analyze(image_path, question, lang, detail_level)

def test():
    """Test function"""
    test_image = r"C:\Users\曾金昌\Pictures\Screenshots\_1_那就全无音讯吧_来自小红书网页版.jpg"
    
    if not os.path.exists(test_image):
        print(f"Test image not found: {test_image}")
        return
    
    print("Testing Simple Vision Fallback...")
    
    fallback = get_simple_fallback()
    
    # Test with normal detail
    print(f"\n{'='*60}")
    print("Detail Level: normal")
    print(f"{'='*60}")
    
    result = fallback.analyze(test_image, "What type of image is this?", "en", "normal")
    print(result)
    
    # Test with detailed (if model is cached)
    print(f"\n{'='*60}")
    print("Detail Level: detailed")
    print(f"{'='*60}")
    
    result = fallback.analyze(test_image, "Describe the content of this image", "en", "detailed")
    print(result)

if __name__ == "__main__":
    test()