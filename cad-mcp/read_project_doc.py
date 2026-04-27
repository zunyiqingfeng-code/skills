#!/usr/bin/env python3
"""
读取项目文档，提取设计需求
"""

import os
from docx import Document

def read_word_doc(filepath):
    """读取Word文档内容"""
    try:
        doc = Document(filepath)
        text = []
        
        # 读取段落
        for i, para in enumerate(doc.paragraphs):
            if para.text.strip():
                # 检查段落样式
                style = para.style.name if para.style else 'Normal'
                text.append(f"[P{i:03d} {style}] {para.text.strip()}")
        
        # 读取表格
        for t_idx, table in enumerate(doc.tables):
            text.append(f"\n[Table {t_idx+1}]")
            for r_idx, row in enumerate(table.rows):
                row_text = []
                for c_idx, cell in enumerate(row.cells):
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text.append(f"  Row {r_idx+1}: {' | '.join(row_text)}")
        
        return "\n".join(text)
    except Exception as e:
        return f"读取失败: {e}"

def extract_design_requirements(content):
    """从内容中提取设计需求"""
    requirements = {
        'building_info': [],
        'room_requirements': [],
        'equipment_list': [],
        'technical_specs': [],
        'drawing_requirements': []
    }
    
    lines = content.split('\n')
    for line in lines:
        line_lower = line.lower()
        
        # 提取建筑信息
        if any(keyword in line_lower for keyword in ['建筑面积', '建筑高度', '层数', '结构']):
            requirements['building_info'].append(line.strip())
        
        # 提取房间要求
        elif any(keyword in line_lower for keyword in ['接待区', '会议室', '办公区', '设备间', '卫生间']):
            requirements['room_requirements'].append(line.strip())
        
        # 提取设备清单
        elif any(keyword in line_lower for keyword in ['空调', '通风', '照明', '配电', '给排水', '消防']):
            requirements['equipment_list'].append(line.strip())
        
        # 提取技术规范
        elif any(keyword in line_lower for keyword in ['规范', '标准', '要求', '规格']):
            requirements['technical_specs'].append(line.strip())
        
        # 提取图纸要求
        elif any(keyword in line_lower for keyword in ['图纸', '平面图', '立面图', '剖面图', '详图', '施工图', '安装图']):
            requirements['drawing_requirements'].append(line.strip())
    
    return requirements

def find_project_doc(directory):
    """查找项目文档"""
    import glob
    # 查找所有docx文件
    docx_files = glob.glob(os.path.join(directory, "*.docx"))
    
    # 过滤掉任务书
    project_docs = [f for f in docx_files if "任务书" not in f and "任务书" not in os.path.basename(f)]
    
    if project_docs:
        return project_docs[0]
    
    # 如果没找到，尝试用其他方式
    for f in os.listdir(directory):
        if f.endswith('.docx') and f != '任务书.docx':
            return os.path.join(directory, f)
    
    return None

def main():
    """主函数"""
    # 项目文档路径
    base_dir = r"C:\Users\曾金昌\Desktop\CAD建模"
    project_doc = find_project_doc(base_dir)
    
    if not project_doc or not os.path.exists(project_doc):
        print(f"项目文档不存在")
        print(f"在目录 {base_dir} 中找到的文件:")
        for f in os.listdir(base_dir):
            if f.endswith('.docx'):
                print(f"  - {f}")
        return
    
    print("=" * 60)
    print("项目文档分析")
    print("=" * 60)
    
    # 读取文档
    content = read_word_doc(project_doc)
    
    # 保存原始内容
    output_dir = r"C:\Users\曾金昌\Desktop\CAD建模\converted"
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, "项目文档_原始内容.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"原始内容已保存到: {output_file}")
    
    # 提取设计需求
    requirements = extract_design_requirements(content)
    
    # 打印需求摘要
    print("\n设计需求摘要:")
    print("-" * 40)
    
    for category, items in requirements.items():
        if items:
            print(f"\n{category}:")
            for item in items[:5]:  # 只显示前5项
                print(f"  - {item}")
            if len(items) > 5:
                print(f"  ... 还有{len(items)-5}项")
    
    # 打印总统计
    print("\n需求统计:")
    print("-" * 40)
    total_items = sum(len(items) for items in requirements.values())
    for category, items in requirements.items():
        print(f"  {category}: {len(items)} 项")
    print(f"  总计: {total_items} 项")
    
    # 保存需求摘要
    req_file = os.path.join(output_dir, "设计需求摘要.txt")
    with open(req_file, 'w', encoding='utf-8') as f:
        f.write("设计需求摘要\n")
        f.write("=" * 60 + "\n\n")
        for category, items in requirements.items():
            if items:
                f.write(f"{category}:\n")
                f.write("-" * 40 + "\n")
                for item in items:
                    f.write(f"- {item}\n")
                f.write("\n")
    
    print(f"\n需求摘要已保存到: {req_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()