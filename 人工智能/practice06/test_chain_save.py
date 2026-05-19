import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 设置环境变量
os.environ["OPENAI_API_KEY"] = "lm-studio"
os.environ["OPENAI_BASE_URL"] = "http://localhost:1234/v1"

from chatbot import (
    ChainedToolContext,
    save_to_file,
    search_files_by_keyword
)


def simulate_chained_save():
    """模拟链式调用保存流程"""
    print("模拟链式调用保存流程")
    print("-" * 40)
    
    # 定义目标路径
    target_dir = r"C:\Users\lufer\PycharmProjects\人工智能\人工智能\practice06"
    
    # 步骤1: 搜索文件（模拟链式调用的第一步）
    print("\n步骤1: 搜索practice05目录下的文件")
    result = search_files_by_keyword("practice05", "def")
    data = json.loads(result)
    
    if data.get("status") == "success" and data.get("files"):
        found_files = [f["filename"] for f in data["files"]]
        print(f"找到文件: {found_files}")
    else:
        print("未找到文件")
        found_files = []
    
    # 步骤2: 准备保存内容
    print("\n步骤2: 准备保存内容")
    content = f"搜索结果:\n"
    content += f"找到 {len(found_files)} 个包含'def'关键词的文件:\n"
    for i, filename in enumerate(found_files, 1):
        content += f"{i}. {filename}\n"
    
    # 步骤3: 保存到文件
    print("\n步骤3: 保存到文件")
    filename = "search_result.txt"
    filepath = os.path.join(target_dir, filename)
    
    # 删除旧文件
    if os.path.exists(filepath):
        os.remove(filepath)
        print(f"已删除旧文件: {filepath}")
    
    result = save_to_file(content, filename)
    print(f"保存结果: {result}")
    
    # 验证
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            saved_content = f.read()
        print(f"\n文件内容验证:")
        print(saved_content)
        print("✓ 保存成功！")
    else:
        print("✗ 文件未创建！")


def test_context_manager():
    """测试上下文管理器"""
    print("\n\n测试上下文管理器")
    print("-" * 40)
    
    context = ChainedToolContext(max_iterations=5)
    
    # 添加步骤
    context.add_step("search_files_by_keyword", {"directory": "practice05", "keyword": "def"}, "搜索结果")
    context.set_variable("found_files", ["chatbot.py", "main.py"])
    context.increment_iteration()
    
    context.add_step("save_to_file", {"content": "测试内容", "filepath": "result.txt"}, "保存成功")
    context.set_variable("saved_file", "result.txt")
    context.increment_iteration()
    
    context.complete("任务完成")
    
    print(f"步骤数: {len(context.steps)}")
    print(f"变量: {context.variables}")
    print(f"最终答案: {context.final_answer}")


if __name__ == "__main__":
    simulate_chained_save()
    test_context_manager()
