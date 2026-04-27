#!/usr/bin/env node

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const os = require('os');

const SKILL_NAME = 'cad-mcp';

// 检测所有存在的 skills 目录
function getAllSkillsDirs() {
  const homeDir = os.homedir();
  const possibleDirs = [
    path.join(homeDir, '.claude', 'skills'),
    path.join(homeDir, '.codex', 'skills'),
    path.join(homeDir, '.cursor', 'skills'),
  ];

  const existingDirs = possibleDirs.filter(dir => fs.existsSync(dir));

  // 如果没有找到任何目录,创建 Claude 默认目录
  if (existingDirs.length === 0) {
    const claudeDir = path.join(homeDir, '.claude', 'skills');
    fs.mkdirSync(claudeDir, { recursive: true });
    return [claudeDir];
  }

  return existingDirs;
}

// 在单个目录中安装或更新
function installToDir(skillsDir) {
  const targetDir = path.join(skillsDir, SKILL_NAME);
  
  console.log(`\n📁 目标目录: ${targetDir}`);

  // 检查是否已安装
  if (fs.existsSync(targetDir)) {
    console.log('⚠️  Skill 已存在，跳过安装...');
    return true;
  }

  // 创建目录并复制当前文件
  try {
    console.log('📦 正在创建技能目录...');
    
    // 获取当前脚本所在目录
    const currentDir = __dirname;
    
    // 创建目标目录
    fs.mkdirSync(targetDir, { recursive: true });
    
    // 复制所有文件
    const files = fs.readdirSync(currentDir);
    for (const file of files) {
      const sourcePath = path.join(currentDir, file);
      const targetPath = path.join(targetDir, file);
      
      // 跳过 install.js 本身，避免递归复制
      if (file === 'install.js' && sourcePath !== targetPath) {
        continue;
      }
      
      const stat = fs.statSync(sourcePath);
      if (stat.isDirectory()) {
        // 复制目录
        copyDirSync(sourcePath, targetPath);
      } else {
        // 复制文件
        fs.copyFileSync(sourcePath, targetPath);
      }
    }
    
    console.log('✅ 安装成功！');
    return true;
  } catch (error) {
    console.error(`❌ 安装失败: ${error.message}`);
    return false;
  }
}

// 递归复制目录
function copyDirSync(source, target) {
  if (!fs.existsSync(target)) {
    fs.mkdirSync(target, { recursive: true });
  }
  
  const files = fs.readdirSync(source);
  for (const file of files) {
    const sourcePath = path.join(source, file);
    const targetPath = path.join(target, file);
    
    const stat = fs.statSync(sourcePath);
    if (stat.isDirectory()) {
      copyDirSync(sourcePath, targetPath);
    } else {
      fs.copyFileSync(sourcePath, targetPath);
    }
  }
}

function install() {
  console.log('🚀 安装 CAD-MCP Skill...\n');

  const skillsDirs = getAllSkillsDirs();
  console.log(`检测到 ${skillsDirs.length} 个 AI 工具目录:\n${skillsDirs.map(d => `  - ${d}`).join('\n')}\n`);

  let successCount = 0;
  for (const dir of skillsDirs) {
    if (installToDir(dir)) {
      successCount++;
    }
  }

  // 安装 Python 依赖(只需要安装一次)
  if (successCount > 0) {
    console.log('\n📦 安装 Python 依赖...');
    try {
      execSync('pip install pywin32>=228 mcp>=0.1.0 pydantic>=2.0.0', { stdio: 'inherit' });
    } catch (error) {
      console.log('⚠️  请手动安装依赖: pip install pywin32>=228 mcp>=0.1.0 pydantic>=2.0.0');
    }

    console.log(`\n✅ 成功安装到 ${successCount}/${skillsDirs.length} 个目录！`);
    console.log('\n使用方法:');
    console.log('  在 Claude/Codex/Cursor 中提到 AutoCAD、CAD、工程制图等关键词');
    console.log('  AI 会自动调用此 skill');
    console.log('\n启动 MCP 服务器:');
    console.log(`  python "${path.join(__dirname, 'src', 'server.py')}"`);
    console.log('\n配置 Claude Desktop:');
    console.log('  在 claude_desktop_config.json 中添加:');
    console.log('  {');
    console.log('    "mcpServers": {');
    console.log('      "CAD-MCP": {');
    console.log('        "command": "python",');
    console.log('        "args": ["' + path.join(__dirname, 'src', 'server.py') + '"]');
    console.log('      }');
    console.log('    }');
    console.log('  }\n');
  } else {
    console.error('\n❌ 所有目录安装均失败');
    process.exit(1);
  }
}

install();