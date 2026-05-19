import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import (
    ChainedToolContext,
    save_to_file,
    search_files_by_keyword,
    load_skill_content
)


def test_chained_workflow():
    """测试链式调用工作流"""
    print("=" * 60)
    print("测试链式调用工作流")
    print("=" * 60)
    
    # 测试场景1: 文件搜索和总结
    print("\n\n场景1: 文件搜索")
    print("-" * 40)
    result = search_files_by_keyword("practice05", "def")
    print(f"搜索结果: {result[:500]}")
    
    data = json.loads(result)
    if data.get("status") == "success" and data.get("files"):
        print(f"找到 {len(data['files'])} 个文件")
        for f in data["files"]:
            print(f"  - {f['filename']}")
    
    # 测试场景2: 技能查询
    print("\n\n场景2: 技能查询")
    print("-" * 40)
    result = load_skill_content("notice")
    print(f"技能内容加载成功: {len(result)} 字符")
    
    # 测试场景3: 文件保存
    print("\n\n场景3: 文件保存")
    print("-" * 40)
    title = "新举措助跑旅游列车 激发消费新活力"
    filepath = "title.txt"
    
    # 先删除可能存在的文件
    if os.path.exists(filepath):
        os.remove(filepath)
        print("已删除旧文件")
    
    result = save_to_file(title, filepath)
    print(f"保存结果: {result}")
    
    # 验证文件
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"文件内容: '{content}'")
        print("✓ 文件保存成功！")
    else:
        print("✗ 文件保存失败！")
    
    # 测试上下文管理器
    print("\n\n场景4: 上下文管理器")
    print("-" * 40)
    context = ChainedToolContext(max_iterations=5)
    
    # 模拟步骤1: 搜索文件
    context.add_step("search_files_by_keyword", {"directory": "practice05", "keyword": "def"}, result)
    context.set_variable("found_files", ["chatbot.py", "main.py"])
    context.increment_iteration()
    
    # 模拟步骤2: 保存结果
    context.add_step("save_to_file", {"content": title, "filepath": "title.txt"}, "保存成功")
    context.set_variable("saved_path", "title.txt")
    context.increment_iteration()
    
    # 完成任务
    context.complete("任务完成！")
    
    print(f"总步骤数: {len(context.steps)}")
    print(f"最终答案: {context.final_answer}")
    print(f"变量: {context.variables}")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    test_chained_workflow()
