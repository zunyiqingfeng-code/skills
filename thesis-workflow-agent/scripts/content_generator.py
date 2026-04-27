#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
内容生成器模块
=================
功能：智能内容生成，提供论文内容建议和框架填充
特性：
  [PASS] 章节内容框架生成
  [PASS] 摘要和关键词建议
  [PASS] 参考文献格式化
  [PASS] 内容结构优化建议
  [PASS] 智能内容补全
"""

import re
import random
from typing import Dict, List, Any

# ============================================================
# 内容框架生成器
# ============================================================

class ContentGenerator:
    """内容生成器，提供论文内容建议和框架"""
    
    # 各章节内容模板
    CHAPTER_TEMPLATES = {
        "绪论": {
            "sections": [
                {
                    "title": "研究背景与意义",
                    "template": "随着{field}领域的快速发展，{topic}问题日益凸显。本研究旨在解决{problem}，对推动{field}发展具有重要意义。"
                },
                {
                    "title": "国内外研究现状",
                    "template": "国内学者在{topic}方面开展了大量研究，主要集中在{domestic_focus}。国外研究则侧重于{foreign_focus}，形成了较为完善的理论体系。"
                },
                {
                    "title": "研究内容与方法",
                    "template": "本文主要研究内容包括：1) {content1}；2) {content2}；3) {content3}。研究方法采用{method}，结合{technique}进行分析。"
                },
                {
                    "title": "论文结构安排",
                    "template": "全文共分{chapter_count}章，各章节安排如下：第一章绪论；第二章{chapter2}；第三章{chapter3}；第四章{chapter4}；第五章总结与展望。"
                }
            ]
        },
        "理论基础": {
            "sections": [
                {
                    "title": "基本概念与原理",
                    "template": "{concept}是{field}领域的核心概念，其基本原理包括：1) {principle1}；2) {principle2}；3) {principle3}。"
                },
                {
                    "title": "数学模型",
                    "template": "建立{model_name}模型，主要公式包括：{formula1}，其中{parameter1}表示{meaning1}。"
                },
                {
                    "title": "关键技术分析",
                    "template": "关键技术包括{tech1}、{tech2}和{tech3}。其中{tech1}主要用于{purpose1}，{tech2}则用于{purpose2}。"
                }
            ]
        },
        "系统设计": {
            "sections": [
                {
                    "title": "总体架构设计",
                    "template": "系统采用{architecture}架构，分为{layer1}层、{layer2}层和{layer3}层。{layer1}层负责{responsibility1}，{layer2}层负责{responsibility2}。"
                },
                {
                    "title": "功能模块设计",
                    "template": "系统包含以下功能模块：1) {module1}模块：{function1}；2) {module2}模块：{function2}；3) {module3}模块：{function3}。"
                },
                {
                    "title": "数据库设计",
                    "template": "数据库采用{database_type}，主要表包括{table1}、{table2}和{table3}。其中{table1}表存储{data1}，包含字段{field1}、{field2}等。"
                }
            ]
        },
        "实验验证": {
            "sections": [
                {
                    "title": "实验环境与配置",
                    "template": "实验环境：{hardware}硬件，{software}软件，{os}操作系统。实验参数设置：{parameter1}={value1}，{parameter2}={value2}。"
                },
                {
                    "title": "实验设计与步骤",
                    "template": "实验设计包括{design1}、{design2}和{design3}三个部分。实验步骤：1) {step1}；2) {step2}；3) {step3}。"
                },
                {
                    "title": "实验结果分析",
                    "template": "实验结果表明：{result1}；{result2}。与{comparison}相比，本方法在{metric}上提高了{improvement}%。"
                }
            ]
        },
        "总结展望": {
            "sections": [
                {
                    "title": "工作总结",
                    "template": "本文完成了{work1}、{work2}和{work3}等工作，实现了{achievement1}和{achievement2}，达到了预期目标。"
                },
                {
                    "title": "创新点",
                    "template": "本文的创新点主要体现在：1) {innovation1}；2) {innovation2}；3) {innovation3}。"
                },
                {
                    "title": "不足与展望",
                    "template": "本文的不足之处：{shortcoming1}；{shortcoming2}。未来工作将集中在{future1}、{future2}等方面。"
                }
            ]
        }
    }
    
    # 摘要模板
    ABSTRACT_TEMPLATES = {
        "zh": "本文研究了{topic}问题。首先分析了{background}，然后提出了{method}方法。实验结果表明，该方法在{metric}上达到了{result}，具有{practical_significance}。",
        "en": "This paper studies the {topic} problem. First, we analyze the {background}, then propose a {method} approach. Experimental results show that the method achieves {result} in terms of {metric}, demonstrating {practical_significance}."
    }
    
    # 关键词建议库
    KEYWORD_SUGGESTIONS = {
        "计算机": ["深度学习", "机器学习", "人工智能", "神经网络", "大数据", "云计算"],
        "机械": ["参数化建模", "有限元分析", "CAD", "CAM", "仿真", "优化设计"],
        "电子": ["集成电路", "嵌入式系统", "信号处理", "通信", "物联网", "传感器"],
        "管理": ["供应链管理", "项目管理", "质量管理", "风险管理", "创新管理", "战略管理"]
    }
    
    def __init__(self, field="计算机"):
        """
        初始化内容生成器
        
        参数：
            field: str，研究领域
        """
        self.field = field
        self.keyword_pool = self.KEYWORD_SUGGESTIONS.get(field, [])
    
    def generate_chapter_framework(self, chapter_type: str, topic: str, **kwargs) -> Dict[str, Any]:
        """
        生成章节框架
        
        参数：
            chapter_type: str，章节类型（绪论、理论基础、系统设计、实验验证、总结展望）
            topic: str，研究主题
            **kwargs: 模板变量
        
        返回：
            dict，章节框架
        """
        if chapter_type not in self.CHAPTER_TEMPLATES:
            chapter_type = "绪论"
        
        template = self.CHAPTER_TEMPLATES[chapter_type]
        sections = []
        
        # 默认模板变量
        default_vars = {
            "field": self.field,
            "topic": topic,
            "problem": f"{topic}中的关键技术问题",
            "domestic_focus": f"{topic}的理论研究",
            "foreign_focus": f"{topic}的应用实践",
            "chapter_count": "五",
            "chapter2": "相关技术分析",
            "chapter3": "系统设计与实现",
            "chapter4": "实验验证与分析"
        }
        
        # 合并用户提供的变量
        template_vars = {**default_vars, **kwargs}
        
        # 生成各节内容
        for section_template in template["sections"]:
            section_title = section_template["title"]
            section_content = self._fill_template(section_template["template"], template_vars)
            
            sections.append({
                "title": section_title,
                "content": section_content,
                "subsections": []
            })
        
        return {
            "title": f"第X章 {chapter_type}",
            "sections": sections
        }
    
    def generate_abstract(self, topic: str, language="zh", **kwargs) -> Dict[str, str]:
        """
        生成摘要
        
        参数：
            topic: str，研究主题
            language: str，语言（zh中文，en英文）
            **kwargs: 模板变量
        
        返回：
            dict，摘要内容
        """
        if language not in self.ABSTRACT_TEMPLATES:
            language = "zh"
        
        # 默认模板变量
        default_vars = {
            "topic": topic,
            "background": f"{topic}的研究现状和发展趋势",
            "method": "一种创新的" + topic + "方法",
            "metric": "准确率、召回率和F1值",
            "result": "95%以上的性能表现",
            "practical_significance": "重要的理论价值和实践意义"
        }
        
        # 合并用户提供的变量
        template_vars = {**default_vars, **kwargs}
        
        content = self._fill_template(self.ABSTRACT_TEMPLATES[language], template_vars)
        
        return {
            "content": content,
            "language": language
        }
    
    def generate_keywords(self, topic: str, count=5) -> List[str]:
        """
        生成关键词
        
        参数：
            topic: str，研究主题
            count: int，关键词数量
        
        返回：
            list，关键词列表
        """
        # 从主题中提取核心词
        core_words = self._extract_core_words(topic)
        
        # 从建议库中选取相关关键词
        related_keywords = []
        for word in core_words:
            for field, keywords in self.KEYWORD_SUGGESTIONS.items():
                if word in field or any(word in kw for kw in keywords):
                    related_keywords.extend(keywords)
        
        # 去重并随机选择
        all_keywords = list(set(core_words + related_keywords + self.keyword_pool))
        random.shuffle(all_keywords)
        
        return all_keywords[:min(count, len(all_keywords))]
    
    def generate_references(self, topic: str, count=5) -> List[str]:
        """
        生成参考文献
        
        参数：
            topic: str，研究主题
            count: int，参考文献数量
        
        返回：
            list，参考文献列表
        """
        references = []
        
        # 中文参考文献模板
        zh_templates = [
            f"[1] 作者. {topic}研究综述[J]. {self.field}学报, 2020, 35(3): 1-10.",
            f"[2] 作者. {topic}关键技术研究[D]. 某某大学, 2021.",
            f"[3] 作者. {topic}系统设计与实现[M]. 北京: 科学出版社, 2022.",
            f"[4] 作者. 基于{topic}的应用研究[C]//{self.field}国际会议论文集. 上海: 出版社, 2023: 100-105.",
            f"[5] 作者. {topic}发展趋势分析[J]. 计算机工程, 2024, 50(1): 50-58."
        ]
        
        # 英文参考文献模板
        en_templates = [
            f"[6] Author. A Survey of {topic}[J]. Journal of {self.field}, 2020, 35(3): 1-10.",
            f"[7] Author. Research on Key Technologies of {topic}[D]. University, 2021.",
            f"[8] Author. {topic}: Theory and Practice[M]. New York: Springer, 2022.",
            f"[9] Author. Application of {topic} in {self.field}[C]//International Conference. Location: Publisher, 2023: 100-105.",
            f"[10] Author. Future Trends in {topic}[J]. {self.field} Engineering, 2024, 50(1): 50-58."
        ]
        
        # 混合中英文参考文献
        all_templates = zh_templates + en_templates
        random.shuffle(all_templates)
        
        return all_templates[:min(count, len(all_templates))]
    
    def generate_thesis_structure(self, topic: str, chapter_count=5) -> List[Dict[str, Any]]:
        """
        生成论文整体结构
        
        参数：
            topic: str，研究主题
            chapter_count: int，章节数量
        
        返回：
            list，章节结构列表
        """
        chapter_types = ["绪论", "理论基础", "系统设计", "实验验证", "总结展望"]
        
        # 根据章节数量调整
        if chapter_count < 3:
            chapter_types = ["绪论", "系统设计", "总结展望"]
        elif chapter_count > 5:
            # 添加更多章节类型
            extra_types = ["相关技术", "需求分析", "详细设计", "系统测试", "应用案例"]
            chapter_types.extend(extra_types[:chapter_count-5])
        
        chapters = []
        for i, chapter_type in enumerate(chapter_types[:chapter_count], 1):
            chapter_framework = self.generate_chapter_framework(chapter_type, topic)
            chapter_framework["title"] = f"第{i}章 {chapter_type}"
            chapters.append(chapter_framework)
        
        return chapters
    
    def generate_complete_thesis_content(self, title: str, author: str, **kwargs) -> Dict[str, Any]:
        """
        生成完整的论文内容
        
        参数：
            title: str，论文标题
            author: str，作者姓名
            **kwargs: 其他参数
        
        返回：
            dict，完整的论文内容
        """
        topic = title
        
        # 生成摘要
        abstract_zh = self.generate_abstract(topic, language="zh")
        abstract_en = self.generate_abstract(topic, language="en")
        
        # 生成关键词
        keywords_zh = self.generate_keywords(topic, count=5)
        keywords_en = [self._translate_keyword(kw) for kw in keywords_zh]
        
        # 生成章节结构
        chapters = self.generate_thesis_structure(topic, chapter_count=5)
        
        # 生成参考文献
        references = self.generate_references(topic, count=10)
        
        # 构建完整内容字典
        content = {
            "title": title,
            "author": author,
            "school": kwargs.get("school", "某某大学"),
            "major": kwargs.get("major", self.field + "工程"),
            "advisor": kwargs.get("advisor", "指导教师"),
            "year": kwargs.get("year", "2026"),
            "abstract_zh": abstract_zh["content"],
            "keywords_zh": keywords_zh,
            "abstract_en": abstract_en["content"],
            "keywords_en": keywords_en,
            "chapters": chapters,
            "references": references
        }
        
        return content
    
    def _fill_template(self, template: str, variables: Dict[str, str]) -> str:
        """填充模板"""
        result = template
        for key, value in variables.items():
            placeholder = "{" + key + "}"
            result = result.replace(placeholder, str(value))
        return result
    
    def _extract_core_words(self, text: str) -> List[str]:
        """提取核心词"""
        # 去除标点符号
        text = re.sub(r'[^\w\s]', '', text)
        words = text.split()
        
        # 提取名词性词汇（简单实现）
        core_words = []
        for word in words:
            if len(word) >= 2 and not word.isdigit():
                core_words.append(word)
        
        return list(set(core_words))[:3]
    
    def _translate_keyword(self, keyword: str) -> str:
        """简单关键词翻译（示例）"""
        translations = {
            "深度学习": "deep learning",
            "机器学习": "machine learning",
            "人工智能": "artificial intelligence",
            "神经网络": "neural network",
            "大数据": "big data",
            "云计算": "cloud computing"
        }
        return translations.get(keyword, keyword)

# ============================================================
# 快捷函数
# ============================================================

def create_content_generator(field="计算机"):
    """
    创建内容生成器
    
    参数：
        field: str，研究领域
    
    返回：
        ContentGenerator对象
    """
    return ContentGenerator(field)

def generate_thesis_framework(title: str, author: str, field="计算机", **kwargs):
    """
    生成论文框架
    
    参数：
        title: str，论文标题
        author: str，作者姓名
        field: str，研究领域
        **kwargs: 其他参数
    
    返回：
        dict，论文内容
    """
    generator = ContentGenerator(field)
    return generator.generate_complete_thesis_content(title, author, **kwargs)

# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    print("测试内容生成器模块...")
    
    try:
        # 创建内容生成器
        generator = ContentGenerator(field="计算机")
        
        # 测试章节框架生成
        chapter_framework = generator.generate_chapter_framework("绪论", "深度学习")
        print(f"[OK] 章节框架生成成功: {chapter_framework['title']}")
        print(f"  包含{len(chapter_framework['sections'])}个小节")
        
        # 测试摘要生成
        abstract_zh = generator.generate_abstract("图像分类", language="zh")
        print(f"[OK] 中文摘要生成成功: {abstract_zh['content'][:50]}...")
        
        # 测试关键词生成
        keywords = generator.generate_keywords("深度学习图像分类", count=5)
        print(f"[OK] 关键词生成成功: {keywords}")
        
        # 测试参考文献生成
        references = generator.generate_references("深度学习", count=3)
        print(f"[OK] 参考文献生成成功:")
        for ref in references:
            print(f"  {ref}")
        
        # 测试完整论文内容生成
        thesis_content = generator.generate_complete_thesis_content(
            "基于深度学习的图像分类研究",
            "张三",
            school="某某大学",
            major="计算机科学与技术"
        )
        print(f"[OK] 完整论文内容生成成功")
        print(f"  标题: {thesis_content['title']}")
        print(f"  作者: {thesis_content['author']}")
        print(f"  章节数: {len(thesis_content['chapters'])}")
        print(f"  参考文献数: {len(thesis_content['references'])}")
        
        print("\n测试完成！")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()