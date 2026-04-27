"""
MATLAB COM接口连接脚本
"""

import win32com.client
import pythoncom
import os
import sys

def connect_matlab():
    """通过COM接口连接MATLAB"""
    try:
        print("[MATLAB] 初始化COM接口...")
        pythoncom.CoInitialize()
        
        print("[MATLAB] 连接MATLAB...")
        matlab = win32com.client.Dispatch("MATLAB.Application")
        
        # 测试连接
        version = get_matlab_version(matlab)
        print(f"[MATLAB] ✓ 连接成功! 版本: {version}")
        
        return matlab
        
    except Exception as e:
        print(f"[MATLAB] ✗ 连接失败: {e}")
        raise

def disconnect_matlab(matlab):
    """断开MATLAB连接"""
    try:
        print("[MATLAB] 正在退出...")
        matlab.Execute("quit")
        print("[MATLAB] ✓ 已退出")
    except Exception as e:
        print(f"[MATLAB] 退出时出错: {e}")
    
    pythoncom.CoUninitialize()
    print("[MATLAB] ✗ 连接已关闭")

def get_matlab_version(matlab):
    """获取MATLAB版本"""
    try:
        result = matlab.Execute("version")
        lines = result.strip().split('\n')
        for line in lines:
            if "'" in line:
                return line.split("'")[1]
        return "未知版本"
    except:
        return "无法获取版本"

def execute_command(matlab, command, silent=False):
    """执行MATLAB命令"""
    if not matlab:
        return {"error": "MATLAB未连接"}
    
    try:
        if not silent:
            cmd_display = command[:80] + "..." if len(command) > 80 else command
            print(f"[MATLAB] 执行: {cmd_display}")
        
        result = matlab.Execute(command)
        
        if not silent and result.strip():
            result_display = result[:200] + "..." if len(result) > 200 else result
            print(f"[MATLAB] 结果: {result_display}")
        
        return {"success": True, "result": result}
        
    except Exception as e:
        error_msg = str(e)
        if not silent:
            print(f"[MATLAB] ✗ 执行错误: {error_msg}")
        return {"success": False, "error": error_msg}

def run_script(matlab, script_path):
    """运行MATLAB脚本文件"""
    if not os.path.exists(script_path):
        return {"error": f"脚本文件不存在: {script_path}"}
    
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            script_content = f.read()
        
        script_name = os.path.basename(script_path)
        print(f"[MATLAB] 运行脚本: {script_name}")
        
        return execute_command(matlab, script_content)
        
    except Exception as e:
        return {"error": f"读取脚本失败: {e}"}

def evaluate_expression(matlab, expression):
    """计算MATLAB表达式并返回数值结果"""
    # 先执行计算
    result = execute_command(matlab, f"result = {expression}; disp(result)", silent=True)
    
    if result["success"]:
        # 尝试解析结果
        output = result["result"].strip()
        try:
            # 尝试转换为数值
            lines = output.split('\n')
            for line in lines:
                line = line.strip()
                if line and not line.startswith('result'):
                    # 移除可能的ans =前缀
                    if '=' in line:
                        line = line.split('=')[1].strip()
                    
                    # 尝试转换为数值
                    try:
                        return float(line)
                    except:
                        # 如果是矩阵，返回字符串表示
                        return line
        except:
            pass
        
        return output
    
    return result

def open_simulink(matlab):
    """打开Simulink"""
    return execute_command(matlab, "simulink")

def create_simple_model(matlab, model_name="test_model"):
    """创建简单的Simulink模型"""
    commands = [
        f"new_system('{model_name}');",
        f"open_system('{model_name}');",
        f"add_block('simulink/Sources/Sine Wave', '{model_name}/Sine');",
        f"add_block('simulink/Sinks/Scope', '{model_name}/Scope');",
        f"add_line('{model_name}', 'Sine/1', 'Scope/1');",
        f"set_param('{model_name}/Sine', 'Amplitude', '2');",
        f"set_param('{model_name}/Sine', 'Frequency', '1');",
        f"save_system('{model_name}');",
        f"disp('模型 {model_name} 创建完成');"
    ]
    
    full_command = "\n".join(commands)
    return execute_command(matlab, full_command)

def simulate_model(matlab, model_name, stop_time=10):
    """仿真Simulink模型"""
    commands = [
        f"open_system('{model_name}');",
        f"set_param('{model_name}', 'StopTime', '{stop_time}');",
        f"sim('{model_name}');",
        f"disp('模型 {model_name} 仿真完成，仿真时间: {stop_time}秒');"
    ]
    
    full_command = "\n".join(commands)
    return execute_command(matlab, full_command)

# 上下文管理器支持
class MatlabSession:
    """MATLAB会话上下文管理器"""
    
    def __enter__(self):
        self.matlab = connect_matlab()
        return self.matlab
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        disconnect_matlab(self.matlab)

# 快速使用函数
def quick_matlab(command=None):
    """快速使用MATLAB"""
    with MatlabSession() as matlab:
        if command:
            return execute_command(matlab, command)
        else:
            # 交互模式
            print("\n" + "="*60)
            print("MATLAB快速交互模式 (输入 'exit' 或按Ctrl+C退出)")
            print("="*60)
            
            while True:
                try:
                    user_cmd = input("\nMATLAB> ").strip()
                    
                    if user_cmd.lower() in ['exit', 'quit', 'q']:
                        break
                    
                    if user_cmd:
                        result = execute_command(matlab, user_cmd)
                        if not result["success"]:
                            print(f"错误: {result.get('error', '未知错误')}")
                            
                except KeyboardInterrupt:
                    print("\n\n中断检测，退出...")
                    break
                except EOFError:
                    break

if __name__ == "__main__":
    # 测试连接
    with MatlabSession() as matlab:
        print("MATLAB连接测试成功!")
        print(f"版本: {get_matlab_version(matlab)}")
        
        # 测试基本命令
        result = execute_command(matlab, "disp('MATLAB COM接口测试成功!'); a = 1+1; disp(['1+1 = ', num2str(a)])")
        print(f"测试结果: {result['success']}")