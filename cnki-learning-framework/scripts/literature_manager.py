#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
文献管理模块 - 管理学术文献、笔记和引用
"""

import json
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

class LiteratureManager:
    """文献管理器"""
    
    def __init__(self, db_path: str = None):
        """
        初始化文献管理器
        
        参数:
            db_path: 文献数据库路径
        """
        if db_path:
            self.db_path = Path(db_path)
        else:
            self.db_path = Path.home() / '.cnki_literature' / 'literature_db.json'
        
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.literature = self._load_literature()
    
    def _load_literature(self) -> Dict:
        """加载文献数据库"""
        if self.db_path.exists():
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_literature(self):
        """保存文献数据库"""
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(self.literature, f, ensure_ascii=False, indent=2)
    
    def add_literature(self, paper_info: Dict) -> str:
        """
        添加文献
        
        参数:
            paper_info: 论文信息字典，包含title, author, year, journal等
        
        返回:
            文献ID
        """
        # 生成文献ID
        paper_id = f"paper_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 添加时间戳
        paper_info['added_at'] = datetime.now().isoformat()
        paper_info['notes'] = []
        paper_info['tags'] = paper_info.get('tags', [])
        
        self.literature[paper_id] = paper_info
        self._save_literature()
        
        return paper_id
    
    def get_literature(self, paper_id: str) -> Optional[Dict]:
        """
        获取文献信息
        
        参数:
            paper_id: 文献ID
        
        返回:
            文献信息字典，如果不存在返回None
        """
        return self.literature.get(paper_id)
    
    def search_literature(self, keyword: str, field: str = 'title') -> List[Dict]:
        """
        搜索文献
        
        参数:
            keyword: 搜索关键词
            field: 搜索字段（title, author, journal, tags）
        
        返回:
            匹配的文献列表
        """
        results = []
        
        for paper_id, paper_info in self.literature.items():
            if field in paper_info:
                if keyword.lower() in str(paper_info[field]).lower():
                    results.append({
                        'id': paper_id,
                        **paper_info
                    })
        
        return results
    
    def add_note(self, paper_id: str, note: str):
        """
        添加笔记
        
        参数:
            paper_id: 文献ID
            note: 笔记内容
        """
        if paper_id in self.literature:
            note_data = {
                'content': note,
                'created_at': datetime.now().isoformat()
            }
            self.literature[paper_id]['notes'].append(note_data)
            self._save_literature()
    
    def add_tag(self, paper_id: str, tag: str):
        """
        添加标签
        
        参数:
            paper_id: 文献ID
            tag: 标签
        """
        if paper_id in self.literature:
            if tag not in self.literature[paper_id]['tags']:
                self.literature[paper_id]['tags'].append(tag)
                self._save_literature()
    
    def get_all_literature(self) -> List[Dict]:
        """
        获取所有文献
        
        返回:
            所有文献列表
        """
        return [
            {'id': paper_id, **paper_info}
            for paper_id, paper_info in self.literature.items()
        ]
    
    def get_literature_by_tag(self, tag: str) -> List[Dict]:
        """
        按标签获取文献
        
        参数:
            tag: 标签
        
        返回:
            匹配的文献列表
        """
        return [
            {'id': paper_id, **paper_info}
            for paper_id, paper_info in self.literature.items()
            if tag in paper_info.get('tags', [])
        ]
    
    def delete_literature(self, paper_id: str):
        """
        删除文献
        
        参数:
            paper_id: 文献ID
        """
        if paper_id in self.literature:
            del self.literature[paper_id]
            self._save_literature()
    
    def export_citations(self, format: str = 'gbt7714') -> str:
        """
        导出引用
        
        参数:
            format: 引用格式（gbt7714, apa, mla）
        
        返回:
            引用字符串
        """
        citations = []
        
        for paper_id, paper_info in self.literature.items():
            if format == 'gbt7714':
                citation = self._format_gbt7714(paper_info)
            elif format == 'apa':
                citation = self._format_apa(paper_info)
            else:
                citation = self._format_mla(paper_info)
            
            citations.append(citation)
        
        return '\n'.join(citations)
    
    def _format_gbt7714(self, paper_info: Dict) -> str:
        """格式化为GB/T 7714-2015格式"""
        authors = paper_info.get('author', '').split(',')
        if len(authors) > 3:
            authors = authors[:3] + ['等']
        
        author_str = ', '.join(authors)
        
        return f"{author_str}. {paper_info.get('title', '')}[J]. {paper_info.get('journal', '')}, {paper_info.get('year', '')}"
    
    def _format_apa(self, paper_info: Dict) -> str:
        """格式化为APA格式"""
        authors = paper_info.get('author', '').split(',')
        author_str = ', '.join(authors)
        
        return f"{author_str} ({paper_info.get('year', '')}). {paper_info.get('title', '')}. {paper_info.get('journal', '')}"
    
    def _format_mla(self, paper_info: Dict) -> str:
        """格式化为MLA格式"""
        authors = paper_info.get('author', '').split(',')
        if len(authors) > 1:
            author_str = f"{authors[1]}, {authors[0][0]}., et al."
        else:
            author_str = authors[0]
        
        return f'"{paper_info.get("title", "")}." {paper_info.get("journal", "")}, {paper_info.get("year", "")}'
