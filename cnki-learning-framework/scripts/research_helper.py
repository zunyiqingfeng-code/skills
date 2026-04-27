#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
研究辅助模块 - 提供研究方法建议和实验设计指导
"""

from typing import Dict, List, Optional

def suggest_method(research_question: str, research_type: str = None) -> Dict[str, any]:
    """
    根据研究问题推荐研究方法
    
    参数:
        research_question: 研究问题
        research_type: 研究类型（qualitative, quantitative, mixed）
    
    返回:
        包含方法建议的字典
    """
    # 根据关键词判断研究类型
    if research_type is None:
        research_type = _infer_research_type(research_question)
    
    method_suggestions = {
        'qualitative': {
            'methods': ['案例研究', '访谈法', '观察法', '内容分析', '扎根理论'],
            'suitable_for': ['探索性研究', '理解性研究', '解释性研究'],
            'data_collection': ['半结构化访谈', '深度访谈', '参与式观察', '文档分析'],
            'analysis': ['主题分析', '话语分析', '叙事分析', '现象学分析']
        },
        'quantitative': {
            'methods': ['问卷调查', '实验研究', '统计分析', '相关分析', '回归分析'],
            'suitable_for': ['验证性研究', '描述性研究', '解释性研究'],
            'data_collection': ['结构化问卷', '实验测量', '二手数据', '传感器数据'],
            'analysis': ['描述性统计', '推断统计', '多元分析', '结构方程模型']
        },
        'mixed': {
            'methods': ['混合方法', '三角验证', '序列设计', '并行设计'],
            'suitable_for': ['综合研究', '验证研究', '拓展研究'],
            'data_collection': ['问卷+访谈', '实验+观察', '文档+测量', '多源数据'],
            'analysis': ['定量+定性分析', '数据三角验证', '结果对比分析', '整合分析']
        }
    }
    
    suggestion = method_suggestions.get(research_type, method_suggestions['quantitative'])
    
    # 根据研究问题细化建议
    refined_suggestion = _refine_suggestion(research_question, suggestion)
    
    return {
        'research_type': research_type,
        'recommended_methods': refined_suggestion['methods'],
        'suitable_for': refined_suggestion['suitable_for'],
        'data_collection': refined_suggestion['data_collection'],
        'analysis': refined_suggestion['analysis'],
        'rationale': _explain_rationale(research_question, research_type)
    }

def _infer_research_type(question: str) -> str:
    """推断研究类型"""
    qualitative_keywords = ['理解', '探索', '体验', '感受', '观点', '态度', '意义']
    quantitative_keywords = ['影响', '关系', '效果', '差异', '程度', '数量', '比例']
    
    qualitative_count = sum(1 for kw in qualitative_keywords if kw in question)
    quantitative_count = sum(1 for kw in quantitative_keywords if kw in question)
    
    if qualitative_count > quantitative_count:
        return 'qualitative'
    elif quantitative_count > qualitative_count:
        return 'quantitative'
    else:
        return 'mixed'

def _refine_suggestion(question: str, suggestion: Dict) -> Dict:
    """根据研究问题细化建议"""
    # 可以根据具体问题进一步细化
    return suggestion

def _explain_rationale(question: str, research_type: str) -> str:
    """解释推荐理由"""
    rationales = {
        'qualitative': f"研究问题'{question}'涉及理解和探索，适合使用定性研究方法深入挖掘现象背后的意义和机制。",
        'quantitative': f"研究问题'{question}'涉及数量关系和验证，适合使用定量研究方法进行统计分析。",
        'mixed': f"研究问题'{question}'既需要理解也需要验证，适合使用混合方法综合利用定性和定量数据的优势。"
    }
    return rationales.get(research_type, "根据研究问题特点推荐相应方法。")

def design_experiment(research_objective: str, variables: List[str] = None) -> Dict[str, any]:
    """
    设计实验方案
    
    参数:
        research_objective: 研究目标
        variables: 变量列表
    
    返回:
        包含实验设计方案的字典
    """
    if variables is None:
        variables = []
    
    experiment_design = {
        'objective': research_objective,
        'hypothesis': _generate_hypothesis(research_objective, variables),
        'independent_variables': _identify_independent_variables(variables),
        'dependent_variables': _identify_dependent_variables(variables),
        'control_variables': _identify_control_variables(variables),
        'experimental_groups': _design_groups(variables),
        'data_collection_plan': _plan_data_collection(research_objective),
        'analysis_plan': _plan_analysis(research_objective, variables)
    }
    
    return experiment_design

def _generate_hypothesis(objective: str, variables: List[str]) -> str:
    """生成研究假设"""
    if variables:
        main_var = variables[0]
        return f"假设{main_var}对{objective}有显著影响"
    return f"假设研究因素对{objective}有显著影响"

def _identify_independent_variables(variables: List[str]) -> List[str]:
    """识别自变量"""
    if variables and len(variables) > 0:
        return variables[:len(variables)//2 + 1]
    return ['主要研究因素']

def _identify_dependent_variables(variables: List[str]) -> List[str]:
    """识别因变量"""
    if variables and len(variables) > 1:
        return variables[len(variables)//2:]
    return ['研究结果指标']

def _identify_control_variables(variables: List[str]) -> List[str]:
    """识别控制变量"""
    control_vars = ['年龄', '性别', '教育程度', '经验水平']
    return control_vars

def _design_groups(variables: List[str]) -> Dict[str, any]:
    """设计实验分组"""
    if variables and len(variables) > 0:
        return {
            'experimental_group': f"{variables[0]}实验组",
            'control_group': "对照组",
            'sample_size': "建议每组30-50个样本"
        }
    return {
        'experimental_group': "实验组",
        'control_group': "对照组",
        'sample_size': "建议每组30-50个样本"
    }

def _plan_data_collection(objective: str) -> Dict[str, str]:
    """规划数据收集"""
    return {
        'method': '问卷调查/实验测量',
        'timing': '实验前后测量',
        'frequency': '根据实验周期确定',
        'tools': '标准化测量工具'
    }

def _plan_analysis(objective: str, variables: List[str]) -> Dict[str, str]:
    """规划数据分析"""
    return {
        'descriptive': '描述性统计分析',
        'inferential': '推断性统计分析',
        'comparison': '组间比较分析',
        'visualization': '数据可视化'
    }

def generate_literature_review(topic: str, num_papers: int = 10) -> Dict[str, any]:
    """
    生成文献综述框架
    
    参数:
        topic: 研究主题
        num_papers: 建议阅读论文数量
    
    返回:
        包含文献综述框架的字典
    """
    review_framework = {
        'topic': topic,
        'search_strategy': {
            'databases': ['中国知网', '万方数据', '维普', 'Web of Science', 'Google Scholar'],
            'keywords': _generate_keywords(topic),
            'time_range': '最近5-10年',
            'language': '中英文文献'
        },
        'review_structure': {
            'introduction': f"介绍{topic}的研究背景和意义",
            'theoretical_basis': f"梳理{topic}相关的理论基础",
            'research_status': f"总结{topic}的研究现状和发展趋势",
            'methodology_review': f"分析{topic}研究中使用的方法",
            'gap_analysis': f"识别{topic}研究中的空白和不足",
            'future_direction': f"提出{topic}的未来研究方向"
        },
        'reading_plan': {
            'total_papers': num_papers,
            'core_papers': num_papers // 2,
            'recent_papers': num_papers // 3,
            'classic_papers': num_papers // 6
        },
        'writing_tips': [
            "按主题组织文献，而非按时间顺序",
            "批判性分析而非简单罗列",
            "识别研究之间的联系和差异",
            "指出研究空白和未来方向",
            "保持客观和学术性"
        ]
    }
    
    return review_framework

def _generate_keywords(topic: str) -> List[str]:
    """生成检索关键词"""
    # 简单的关键词生成逻辑
    words = topic.split()
    keywords = [topic]
    
    # 生成相关关键词
    for word in words:
        keywords.append(f"{word}研究")
        keywords.append(f"{word}方法")
    
    return keywords[:10]  # 返回前10个关键词

def suggest_citation_style(field: str) -> str:
    """
    根据学科领域推荐引用格式
    
    参数:
        field: 学科领域
    
    返回:
        推荐的引用格式
    """
    style_map = {
        '工程': 'GB/T 7714-2015',
        '计算机': 'IEEE',
        '医学': 'Vancouver',
        '心理学': 'APA',
        '人文': 'MLA',
        '社会科学': 'APA',
        '自然科学': 'GB/T 7714-2015'
    }
    
    return style_map.get(field, 'GB/T 7714-2015')

def check_paper_quality(paper_info: Dict) -> Dict[str, any]:
    """
    检查论文质量
    
    参数:
        paper_info: 论文信息
    
    返回:
        包含质量评估的字典
    """
    quality_check = {
        'journal_impact': _check_journal_impact(paper_info),
        'citation_count': _check_citation_count(paper_info),
        'author_reputation': _check_author_reputation(paper_info),
        'methodology': _check_methodology(paper_info),
        'data_quality': _check_data_quality(paper_info),
        'overall_score': _calculate_overall_score(paper_info)
    }
    
    return quality_check

def _check_journal_impact(paper_info: Dict) -> str:
    """检查期刊影响力"""
    journal = paper_info.get('journal', '')
    # 这里可以添加期刊影响力数据库查询
    return "需要查询期刊影响因子"

def _check_citation_count(paper_info: Dict) -> str:
    """检查引用次数"""
    citations = paper_info.get('citations', 0)
    if citations > 100:
        return "高引用"
    elif citations > 50:
        return "中等引用"
    else:
        return "低引用"

def _check_author_reputation(paper_info: Dict) -> str:
    """检查作者声誉"""
    # 这里可以添加作者声誉数据库查询
    return "需要查询作者背景"

def _check_methodology(paper_info: Dict) -> str:
    """检查研究方法"""
    methods = paper_info.get('methods', [])
    if methods:
        return f"使用了{len(methods)}种方法"
    return "方法信息不完整"

def _check_data_quality(paper_info: Dict) -> str:
    """检查数据质量"""
    # 这里可以添加数据质量评估逻辑
    return "需要评估数据来源和样本"

def _calculate_overall_score(paper_info: Dict) -> str:
    """计算综合评分"""
    # 简化的评分逻辑
    return "需要更多信息进行评估"
