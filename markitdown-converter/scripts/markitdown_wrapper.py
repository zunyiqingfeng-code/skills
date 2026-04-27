#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MarkItDown包装器 - 为OpenCode提供文档转换接口
基于Microsoft MarkItDown项目：https://github.com/microsoft/markitdown
"""

import os
import sys
import time
import argparse
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List, Union, BinaryIO
from datetime import datetime

# 首先配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("markitdown_converter")

# 添加markitdown包到路径
skill_dir = Path(__file__).parent.parent
repo_dir = skill_dir / "repo"
markitdown_src_dir = repo_dir / "packages" / "markitdown" / "src"

# 尝试导入markitdown（优先从系统路径，其次从本地仓库）
MARKITDOWN_AVAILABLE = False
MarkItDown = None
ConversionResult = None

try:
    # 首先尝试从系统路径导入（已安装的包）
    from markitdown import MarkItDown as SystemMarkItDown
    from markitdown.core import ConversionResult as SystemConversionResult
    MarkItDown = SystemMarkItDown
    ConversionResult = SystemConversionResult
    MARKITDOWN_AVAILABLE = True
    logger.info("使用系统安装的MarkItDown包")
except ImportError:
    # 系统路径导入失败，尝试从本地仓库导入
    try:
        sys.path.insert(0, str(markitdown_src_dir))
        from markitdown import MarkItDown as LocalMarkItDown
        from markitdown.core import ConversionResult as LocalConversionResult
        MarkItDown = LocalMarkItDown
        ConversionResult = LocalConversionResult
        MARKITDOWN_AVAILABLE = True
        logger.info(f"使用本地仓库的MarkItDown包: {markitdown_src_dir}")
    except ImportError as e:
        MARKITDOWN_AVAILABLE = False
        logger.warning(f"MarkItDown不可用: {e}")
        logger.warning("请安装依赖: pip install 'markitdown[all]'")

class MarkItDownWrapper:
    """MarkItDown转换器包装类"""
    
    def __init__(self, **kwargs):
        """
        初始化MarkItDown转换器
        
        Args:
            enable_plugins (bool): 是否启用插件系统
            llm_client: LLM客户端实例（如OpenAI）
            llm_model (str): LLM模型名称
            llm_prompt (str): 自定义提示词
            docintel_endpoint (str): Azure Document Intelligence端点
            docintel_key (str): Azure Document Intelligence密钥
            **kwargs: 其他传递给MarkItDown的参数
        """
        if not MARKITDOWN_AVAILABLE:
            raise ImportError("MarkItDown包不可用，请先安装: pip install 'markitdown[all]'")
        
        self.kwargs = kwargs
        self.converter = MarkItDown(**kwargs)
        logger.info(f"MarkItDown转换器初始化完成，参数: {kwargs}")
    
    def convert(self, input_path: Union[str, Path, BinaryIO], 
                output_path: Optional[Union[str, Path]] = None,
                **convert_kwargs) -> Dict[str, Any]:
        """
        转换文件为Markdown
        
        Args:
            input_path: 输入文件路径或文件对象
            output_path: 输出文件路径（可选）
            **convert_kwargs: 其他转换参数
            
        Returns:
            Dict: 包含转换结果和元数据
        """
        start_time = time.time()
        
        try:
            # 执行转换
            result = self.converter.convert(input_path, **convert_kwargs)
            
            # 计算处理时间
            processing_time = time.time() - start_time
            
            # 构建结果字典
            output_dict = {
                "success": True,
                "text_content": result.text_content,
                "metadata": result.metadata,
                "processing_time": processing_time,
                "input_type": getattr(input_path, 'name', str(input_path)) 
                if hasattr(input_path, 'name') else str(input_path)
            }
            
            # 如果指定了输出路径，保存文件
            if output_path:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(result.text_content)
                
                output_dict["output_file"] = str(output_path)
                output_dict["file_size"] = os.path.getsize(output_path)
                logger.info(f"转换结果已保存到: {output_path}")
            
            logger.info(f"文件转换成功: {output_dict['input_type']} -> {output_dict.get('output_file', '内存')} "
                       f"(耗时: {processing_time:.2f}秒)")
            
            return output_dict
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"文件转换失败: {e}", exc_info=True)
            
            return {
                "success": False,
                "error": str(e),
                "processing_time": processing_time,
                "input_type": str(input_path)
            }
    
    def convert_with_ocr(self, input_path: Union[str, Path], 
                         llm_client=None,
                         llm_model: str = "gpt-4o",
                         output_path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
        """
        使用OCR功能转换文件（图片、PDF等）
        
        Args:
            input_path: 输入文件路径
            llm_client: LLM客户端实例
            llm_model: LLM模型名称
            output_path: 输出文件路径
            
        Returns:
            Dict: 转换结果
        """
        # 检查OCR插件是否可用
        try:
            # 尝试启用OCR插件
            converter = MarkItDown(
                enable_plugins=True,
                llm_client=llm_client,
                llm_model=llm_model,
                **self.kwargs
            )
            
            # 执行转换
            result = converter.convert(input_path)
            
            # 处理输出
            output_dict = {
                "success": True,
                "text_content": result.text_content,
                "metadata": result.metadata,
                "ocr_used": True,
                "llm_model": llm_model
            }
            
            if output_path:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(result.text_content)
                output_dict["output_file"] = str(output_path)
            
            return output_dict
            
        except Exception as e:
            logger.error(f"OCR转换失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "ocr_used": True,
                "error_type": "OCR_ERROR"
            }
    
    def convert_with_azure(self, input_path: Union[str, Path],
                          endpoint: str,
                          api_key: str,
                          output_path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
        """
        使用Azure Document Intelligence转换文件
        
        Args:
            input_path: 输入文件路径
            endpoint: Azure端点
            api_key: API密钥
            output_path: 输出文件路径
            
        Returns:
            Dict: 转换结果
        """
        try:
            converter = MarkItDown(
                docintel_endpoint=endpoint,
                docintel_key=api_key,
                **self.kwargs
            )
            
            result = converter.convert(input_path)
            
            output_dict = {
                "success": True,
                "text_content": result.text_content,
                "metadata": result.metadata,
                "azure_used": True,
                "service": "Azure Document Intelligence"
            }
            
            if output_path:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(result.text_content)
                output_dict["output_file"] = str(output_path)
            
            return output_dict
            
        except Exception as e:
            logger.error(f"Azure转换失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "azure_used": True,
                "error_type": "AZURE_ERROR"
            }
    
    def list_plugins(self) -> List[str]:
        """
        列出可用的插件
        
        Returns:
            List[str]: 插件列表
        """
        try:
            # 尝试获取插件信息
            result = self.converter.convert("")  # 空转换以获取插件信息
            plugins = getattr(result, 'plugins', [])
            return plugins
        except:
            return ["插件系统未启用或不可用"]

class BatchProcessor:
    """批量文件处理器"""
    
    def __init__(self, input_dir: Union[str, Path], 
                 output_dir: Union[str, Path],
                 recursive: bool = True,
                 file_patterns: Optional[List[str]] = None):
        """
        初始化批量处理器
        
        Args:
            input_dir: 输入目录
            output_dir: 输出目录
            recursive: 是否递归处理子目录
            file_patterns: 文件模式列表，如 ["*.pdf", "*.docx"]
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.recursive = recursive
        self.file_patterns = file_patterns or ["*.pdf", "*.docx", "*.xlsx", "*.pptx", "*.txt"]
        
        if not self.input_dir.exists():
            raise ValueError(f"输入目录不存在: {self.input_dir}")
        
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def get_files(self) -> List[Path]:
        """获取要处理的文件列表"""
        files = []
        
        if self.recursive:
            for pattern in self.file_patterns:
                files.extend(self.input_dir.rglob(pattern))
        else:
            for pattern in self.file_patterns:
                files.extend(self.input_dir.glob(pattern))
        
        # 去重并排序
        files = sorted(set(files))
        return files
    
    def process(self, wrapper: Optional[MarkItDownWrapper] = None, 
                **convert_kwargs) -> Dict[str, Any]:
        """
        批量处理文件
        
        Args:
            wrapper: MarkItDownWrapper实例
            **convert_kwargs: 转换参数
            
        Returns:
            Dict: 批量处理结果
        """
        if wrapper is None:
            wrapper = MarkItDownWrapper()
        
        files = self.get_files()
        total_files = len(files)
        
        if total_files == 0:
            return {
                "success": False,
                "error": f"未找到匹配的文件: {self.file_patterns}",
                "processed": 0,
                "total": 0
            }
        
        logger.info(f"开始批量处理: {total_files}个文件")
        
        results = {
            "total_files": total_files,
            "successful": 0,
            "failed": 0,
            "processed_files": [],
            "start_time": datetime.now().isoformat()
        }
        
        for i, file_path in enumerate(files, 1):
            try:
                # 计算输出路径（保持相对目录结构）
                rel_path = file_path.relative_to(self.input_dir)
                output_path = self.output_dir / rel_path.with_suffix('.md')
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                logger.info(f"处理文件 ({i}/{total_files}): {file_path}")
                
                # 执行转换
                result = wrapper.convert(file_path, output_path=output_path, **convert_kwargs)
                
                if result["success"]:
                    results["successful"] += 1
                    result["file_index"] = i
                    results["processed_files"].append(result)
                    logger.info(f"✓ 成功: {file_path.name}")
                else:
                    results["failed"] += 1
                    logger.error(f"✗ 失败: {file_path.name} - {result.get('error', '未知错误')}")
                    
            except Exception as e:
                results["failed"] += 1
                logger.error(f"✗ 异常: {file_path.name} - {e}")
        
        results["end_time"] = datetime.now().isoformat()
        results["success_rate"] = results["successful"] / total_files if total_files > 0 else 0
        
        logger.info(f"批量处理完成: {results['successful']}成功, {results['failed']}失败, "
                   f"成功率: {results['success_rate']:.1%}")
        
        return results

# ===== 便捷函数 =====

def convert_file(input_path: Union[str, Path], 
                 output_path: Optional[Union[str, Path]] = None,
                 **kwargs) -> Dict[str, Any]:
    """
    单文件转换便捷函数
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径
        **kwargs: 传递给MarkItDownWrapper的参数
        
    Returns:
        Dict: 转换结果
    """
    wrapper = MarkItDownWrapper(**kwargs)
    return wrapper.convert(input_path, output_path)

def convert_to_markdown(input_path: Union[str, Path], 
                       **kwargs) -> str:
    """
    转换文件并返回Markdown文本
    
    Args:
        input_path: 输入文件路径
        **kwargs: 传递给MarkItDownWrapper的参数
        
    Returns:
        str: Markdown文本
    """
    wrapper = MarkItDownWrapper(**kwargs)
    result = wrapper.convert(input_path)
    
    if result["success"]:
        return result["text_content"]
    else:
        raise ValueError(f"转换失败: {result.get('error', '未知错误')}")

def batch_convert(input_dir: Union[str, Path],
                  output_dir: Union[str, Path],
                  recursive: bool = True,
                  file_patterns: Optional[List[str]] = None,
                  **kwargs) -> Dict[str, Any]:
    """
    批量转换便捷函数
    
    Args:
        input_dir: 输入目录
        output_dir: 输出目录
        recursive: 是否递归处理
        file_patterns: 文件模式列表
        **kwargs: 传递给MarkItDownWrapper的参数
        
    Returns:
        Dict: 批量处理结果
    """
    processor = BatchProcessor(input_dir, output_dir, recursive, file_patterns)
    wrapper = MarkItDownWrapper(**kwargs)
    return processor.process(wrapper)

def convert_with_ocr(input_path: Union[str, Path],
                    llm_client=None,
                    llm_model: str = "gpt-4o",
                    output_path: Optional[Union[str, Path]] = None,
                    **kwargs) -> Dict[str, Any]:
    """
    使用OCR转换便捷函数
    
    Args:
        input_path: 输入文件路径
        llm_client: LLM客户端
        llm_model: LLM模型
        output_path: 输出文件路径
        **kwargs: 其他参数
        
    Returns:
        Dict: 转换结果
    """
    wrapper = MarkItDownWrapper(**kwargs)
    return wrapper.convert_with_ocr(input_path, llm_client, llm_model, output_path)

def convert_with_azure(input_path: Union[str, Path],
                      endpoint: str,
                      api_key: str,
                      output_path: Optional[Union[str, Path]] = None,
                      **kwargs) -> Dict[str, Any]:
    """
    使用Azure转换便捷函数
    
    Args:
        input_path: 输入文件路径
        endpoint: Azure端点
        api_key: API密钥
        output_path: 输出文件路径
        **kwargs: 其他参数
        
    Returns:
        Dict: 转换结果
    """
    wrapper = MarkItDownWrapper(**kwargs)
    return wrapper.convert_with_azure(input_path, endpoint, api_key, output_path)

def list_plugins(**kwargs) -> List[str]:
    """
    列出插件便捷函数
    
    Args:
        **kwargs: 传递给MarkItDownWrapper的参数
        
    Returns:
        List[str]: 插件列表
    """
    wrapper = MarkItDownWrapper(**kwargs)
    return wrapper.list_plugins()

# ===== 命令行接口 =====

def main():
    """命令行主函数"""
    parser = argparse.ArgumentParser(description="MarkItDown文档转换工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # convert命令
    convert_parser = subparsers.add_parser("convert", help="转换单个文件")
    convert_parser.add_argument("input", help="输入文件路径")
    convert_parser.add_argument("-o", "--output", help="输出文件路径")
    convert_parser.add_argument("--use-ocr", action="store_true", help="启用OCR")
    convert_parser.add_argument("--llm-model", default="gpt-4o", help="LLM模型")
    convert_parser.add_argument("--enable-plugins", action="store_true", help="启用插件")
    
    # batch命令
    batch_parser = subparsers.add_parser("batch", help="批量转换文件")
    batch_parser.add_argument("input_dir", help="输入目录")
    batch_parser.add_argument("output_dir", help="输出目录")
    batch_parser.add_argument("--recursive", action="store_true", help="递归处理")
    batch_parser.add_argument("--patterns", nargs="+", default=["*.pdf", "*.docx"], 
                             help="文件模式")
    
    # plugins命令
    plugins_parser = subparsers.add_parser("plugins", help="列出插件")
    
    args = parser.parse_args()
    
    if args.command == "convert":
        kwargs = {
            "enable_plugins": args.enable_plugins
        }
        
        if args.use_ocr:
            result = convert_with_ocr(
                args.input,
                llm_model=args.llm_model,
                output_path=args.output,
                **kwargs
            )
        else:
            result = convert_file(args.input, args.output, **kwargs)
        
        if result["success"]:
            print(f"✓ 转换成功: {args.input}")
            if args.output:
                print(f"  输出文件: {args.output}")
            print(f"  处理时间: {result.get('processing_time', 0):.2f}秒")
        else:
            print(f"✗ 转换失败: {result.get('error', '未知错误')}")
            
    elif args.command == "batch":
        result = batch_convert(
            args.input_dir,
            args.output_dir,
            recursive=args.recursive,
            file_patterns=args.patterns
        )
        
        print(f"批量处理完成:")
        print(f"  总文件数: {result['total_files']}")
        print(f"  成功: {result['successful']}")
        print(f"  失败: {result['failed']}")
        print(f"  成功率: {result['success_rate']:.1%}")
        
    elif args.command == "plugins":
        plugins = list_plugins()
        print("可用插件:")
        for plugin in plugins:
            print(f"  - {plugin}")
            
    else:
        parser.print_help()

if __name__ == "__main__":
    main()