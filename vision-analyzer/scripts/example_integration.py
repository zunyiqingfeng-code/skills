#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
视觉技能集成示例
展示如何在OpenCode环境中使用视觉分析功能
"""

import sys
import os
from pathlib import Path

# 添加技能目录到路径
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

# 导入视觉处理器
try:
    from scripts.vision_processor import get_vision_processor
    from scripts.vision_helper import analyze_image, test_connection, get_stats
    print("[OK] 视觉功能导入成功")
except ImportError as e:
        print(f"[ERROR] 导入失败: {e}")
    sys.exit(1)

def example_1_basic_analysis():
    """示例1: 基本图片分析"""
    print("\n" + "="*60)
    print("示例1: 基本图片分析")
    print("="*60)
    
    # 使用测试图片
    test_images = [
        r"C:\Users\曾金昌\Pictures\Screenshots\4dc7dab7-349b-4302-91b6-a55d8c8d0b4c.png",
        r"C:\Users\曾金昌\Pictures\Screenshots\5002_small.png"
    ]
    
    for img_path in test_images:
        img_file = Path(img_path)
        if not img_file.exists():
            print(f"测试图片不存在: {img_path}")
            continue
        
        print(f"\n分析图片: {img_file.name}")
        print(f"文件大小: {img_file.stat().st_size} 字节")
        
        try:
            # 使用默认设置分析
            result = analyze_image(str(img_file), "请描述这张图片的内容", "zh", "normal")
            print(f"结果:\n{result[:300]}..." if len(result) > 300 else result)
        except Exception as e:
            print(f"分析失败: {type(e).__name__}: {e}")

def example_2_multilingual_analysis():
    """示例2: 多语言分析"""
    print("\n" + "="*60)
    print("示例2: 多语言分析")
    print("="*60)
    
    # 选择一个测试图片
    test_img = r"C:\Users\曾金昌\Pictures\Screenshots\4dc7dab7-349b-4302-91b6-a55d8c8d0b4c.png"
    
    if not Path(test_img).exists():
        print(f"测试图片不存在: {test_img}")
        return
    
    # 不同语言的分析
    languages = [
        ("中文", "zh", "请描述这张图片的内容"),
        ("英文", "en", "Describe this image in detail"),
        ("日文", "ja", "この画像の内容を詳しく説明してください"),
        ("韩文", "ko", "이 이미지의 내용을 자세히 설명해 주세요")
    ]
    
    for lang_name, lang_code, question in languages:
        print(f"\n{lang_name}分析:")
        try:
            result = analyze_image(test_img, question, lang_code, "normal")
            print(f"结果:\n{result[:200]}..." if len(result) > 200 else result)
        except Exception as e:
            print(f"分析失败: {type(e).__name__}: {e}")

def example_3_auto_detection():
    """示例3: 自动检测和处理器使用"""
    print("\n" + "="*60)
    print("示例3: 自动检测和处理器使用")
    print("="*60)
    
    processor = get_vision_processor()
    
    # 模拟用户消息
    test_messages = [
        "帮我看看这个截图: C:\\Users\\曾金昌\\Pictures\\Screenshots\\4dc7dab7-349b-4302-91b6-a55d8c8d0b4c.png",
        "分析这个图片 https://example.com/test.jpg",
        "用英文描述这张图片",
        "这个图表显示什么数据？",
        "普通文本，没有图片引用"
    ]
    
    for msg in test_messages:
        print(f"\n用户消息: {msg}")
        
        # 检测图片引用
        detections = processor.detect_image_references(msg)
        print(f"  检测到 {len(detections)} 个图片引用")
        
        # 处理消息
        result_text, analyzed = processor.process_message(msg, is_user_message=True)
        
        if analyzed:
            print(f"  执行了分析: 是")
            if result_text:
                print(f"  结果预览:\n  {result_text[:150]}..." if len(result_text) > 150 else f"  {result_text}")
        else:
            print(f"  执行了分析: 否")

def example_4_statistics_and_monitoring():
    """示例4: 统计和监控"""
    print("\n" + "="*60)
    print("示例4: 统计和监控")
    print("="*60)
    
    # 测试API连接
    print("\n1. API连接测试:")
    print(test_connection())
    
    # 获取视觉统计
    print("\n2. 视觉功能统计:")
    vision_stats = get_stats()
    for key, value in vision_stats.items():
        print(f"  {key}: {value}")
    
    # 获取处理器统计
    print("\n3. 处理器统计:")
    processor = get_vision_processor()
    proc_stats = processor.get_processor_stats()
    
    for category, stats in proc_stats.items():
        print(f"  [{category}]")
        for key, value in stats.items():
            print(f"    {key}: {value}")

def example_5_opencode_integration_pattern():
    """示例5: OpenCode集成模式"""
    print("\n" + "="*60)
    print("示例5: OpenCode集成模式")
    print("="*60)
    
    print("""
在OpenCode技能中，视觉处理器可以这样集成：

1. 技能触发时，检查消息中的图片引用
2. 自动分析检测到的图片
3. 将分析结果包含在回复中
4. 提供多语言和详细程度控制

集成代码示例：

```python
# 在技能处理函数中
def process_user_request(message: str) -> str:
    # 获取视觉处理器
    processor = get_vision_processor()
    
    # 处理消息中的图片引用
    image_analysis, has_analysis = processor.process_message(message)
    
    # 构建回复
    response_parts = []
    
    if has_analysis:
        response_parts.append("📸 图片分析结果:")
        response_parts.append(image_analysis)
    
    # 添加其他回复内容...
    
    return "\\n\\n".join(response_parts)
```

关键特性：
- 自动检测图片路径和URL
- 支持多语言输出
- 智能错误处理
- 结果缓存优化性能
- 完整的统计监控
""")

def main():
    """主函数 - 运行所有示例"""
    print("视觉技能集成示例")
    print("="*60)
    
    # 检查依赖
    try:
        import openai
        import httpx
        from PIL import Image
        print("✅ 所有依赖已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install openai httpx pillow")
        return
    
    # 运行示例
    examples = [
        example_1_basic_analysis,
        example_2_multilingual_analysis,
        example_3_auto_detection,
        example_4_statistics_and_monitoring,
        example_5_opencode_integration_pattern
    ]
    
    for i, example_func in enumerate(examples, 1):
        try:
            example_func()
        except Exception as e:
            print(f"\n示例{i}执行失败: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("示例执行完成")
    print("="*60)
    
    # 最终建议
    print("""
部署建议：
1. 将 vision-analyzer 技能目录复制到 ~/.claude/skills/
2. OpenCode 会自动检测并加载技能
3. 当用户提到图片或相关关键词时自动触发
4. 确保 API 密钥在 vision_helper.py 中正确配置
    """)

if __name__ == "__main__":
    main()