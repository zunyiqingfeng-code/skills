# 文件整理技能参考文档

## 技能概述
文件整理技能是一个自动整理桌面文件的工具，能够按文件类型智能分类，保持工作区整洁。

## 文件分类规则

### 标准分类
| 类别 | 扩展名 | 描述 |
|------|--------|------|
| 文档 | .doc, .docx, .pdf, .txt, .md, .rtf, .odt | 文字处理文档 |
| 图片 | .jpg, .jpeg, .png, .gif, .bmp, .svg, .webp | 图像文件 |
| 脚本 | .py, .bat, .sh, .ps1, .js, .ts, .cpp, .java | 代码和脚本文件 |
| 数据 | .csv, .xlsx, .xls, .json, .xml, .sql, .db | 数据文件 |
| 压缩 | .zip, .rar, .7z, .tar, .gz, .bz2 | 压缩文件 |
| 其他 | 所有其他扩展名 | 未分类文件 |

### 特殊处理规则
1. **系统文件**: 跳过隐藏文件和系统文件
2. **程序文件**: 跳过 .exe, .msi, .dll 等程序文件
3. **临时文件**: 跳过 .tmp, .temp, .log 等临时文件
4. **配置文件**: 跳过 .ini, .cfg, .config 等配置文件

## 技能参数

### 命令行参数
```bash
# 基本使用
claude /desktop-cleanup

# 快速模式（不询问确认）
claude /desktop-cleanup --quick

# 模拟运行
claude /desktop-cleanup --dry-run

# 指定桌面路径
claude /desktop-cleanup --path "C:\Users\用户名\Desktop"

# 自定义最大文件数阈值
claude /desktop-cleanup --max-files 50
```

### Python脚本参数
```python
organizer = DesktopOrganizer(
    desktop_path="C:/Users/用户名/Desktop",  # 可选，默认自动检测
    max_files=20,  # 询问确认的阈值
    dry_run=False,  # 模拟运行
    quick_mode=False  # 快速模式
)
```

## 工作流程

### 1. 分析阶段
1. 扫描桌面文件和文件夹
2. 统计文件类型分布
3. 评估整理需求
4. 生成分析报告

### 2. 准备阶段
1. 创建分类文件夹（如果不存在）
2. 检查磁盘空间
3. 验证文件权限
4. 准备备份（可选）

### 3. 执行阶段
1. 按分类移动文件
2. 处理文件名冲突
3. 更新文件属性
4. 记录操作日志

### 4. 报告阶段
1. 生成整理报告
2. 保存统计信息
3. 提供建议
4. 清理临时文件

## 错误处理

### 常见错误及解决方案
| 错误类型 | 原因 | 解决方案 |
|----------|------|----------|
| 权限不足 | 文件被系统或其他程序占用 | 跳过该文件，记录日志 |
| 磁盘空间不足 | 目标磁盘空间不够 | 中止操作，提示用户 |
| 路径无效 | 桌面路径不存在 | 使用默认路径或提示用户 |
| 文件名冲突 | 目标文件夹已有同名文件 | 添加数字后缀重命名 |

### 安全措施
1. **确认机制**: 移动大量文件前询问用户确认
2. **备份选项**: 支持整理前备份重要文件
3. **回滚功能**: 保留操作记录，支持撤销
4. **进度保存**: 支持中断后继续

## 性能优化

### 批量操作
```python
# 批量移动文件，减少IO操作
for category, file_list in categorized_files.items():
    if file_list:
        batch_move_files(file_list, target_dirs[category])
```

### 并行处理
```python
# 使用多线程处理小文件
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as executor:
    futures = []
    for file_path in small_files:
        future = executor.submit(process_file, file_path)
        futures.append(future)
```

### 缓存机制
```python
# 缓存文件类型检测结果
file_type_cache = {}

def get_file_type(file_path):
    if file_path in file_type_cache:
        return file_type_cache[file_path]
    
    file_type = detect_file_type(file_path)
    file_type_cache[file_path] = file_type
    return file_type
```

## 扩展功能

### 自定义分类规则
用户可以在 `~/.claude/file-categories.json` 中定义自定义分类规则：
```json
{
    "custom_categories": {
        "学术论文": [".tex", ".bib", ".cls"],
        "设计文件": [".psd", ".ai", ".sketch"],
        "视频文件": [".mp4", ".avi", ".mov"]
    }
}
```

### 智能识别
1. **内容分析**: 通过文件头识别真实文件类型
2. **项目识别**: 识别相关文件组（如Git项目）
3. **时间排序**: 按修改时间组织文件
4. **重复检测**: 使用哈希值检测重复文件

### 定期整理
结合 `/loop` 命令实现定期整理：
```bash
# 每天整理一次
claude /loop 1d /desktop-cleanup --quick

# 每周一整理
claude /loop 7d /desktop-cleanup --report
```

## 集成示例

### 与DS系统集成
```python
# 在DS系统中调用文件整理技能
def organize_desktop_callback():
    """DS系统回调函数"""
    organizer = DesktopOrganizer()
    result = organizer.organize_files(dry_run=False)
    
    if result:
        report = organizer.generate_report()
        return {
            'success': True,
            'report': report,
            'stats': organizer.stats
        }
    else:
        return {
            'success': False,
            'error': '整理失败'
        }
```

### 与Claude Code集成
```yaml
# 在Claude Code配置中引用技能
skills:
  - file-organizer

hooks:
  SessionStart:
    - type: command
      command: python3 ${CLAUDE_PROJECT_DIR}/.claude/skills/file-organizer/scripts/check_desktop.py
```

## 维护建议

### 定期维护
1. **更新分类规则**: 根据新文件类型更新规则
2. **优化性能**: 监控整理耗时，优化算法
3. **用户反馈**: 收集用户反馈，改进体验
4. **错误修复**: 定期修复发现的错误

### 版本管理
1. **语义化版本**: 使用语义化版本控制
2. **更新日志**: 维护详细的更新日志
3. **向后兼容**: 确保新版本向后兼容
4. **测试覆盖**: 保持足够的测试覆盖率

## 故障排除

### Q: 整理后找不到文件？
A: 检查分类文件夹，使用搜索功能，或查看整理日志。

### Q: 整理过程被中断？
A: 使用 `--resume` 参数继续未完成的整理。

### Q: 想恢复整理前的状态？
A: 使用备份文件或撤销日志恢复。

### Q: 分类规则不满足需求？
A: 自定义分类规则或联系开发者添加新规则。

## 联系支持
如有问题或建议，请：
1. 查看详细文档
2. 提交GitHub Issue
3. 联系开发者邮箱
4. 加入用户讨论组