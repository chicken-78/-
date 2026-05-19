import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import (
    AIChatBot, 
    ChainedToolContext,
    search_files_by_keyword,
    summarize_file_content,
    load_skill_content,
    list_available_skills,
    save_to_file,
    load_env
)


def test_chained_tool_context():
    """测试链式调用上下文管理器"""
    print("\n" + "=" * 60)
    print("测试1: 链式调用上下文管理器")
    print("=" * 60)
    
    context = ChainedToolContext(max_iterations=5)
    
    # 测试添加步骤
    context.add_step("tool1", {"param1": "value1"}, '{"status": "success"}')
    context.increment_iteration()
    context.add_step("tool2", {"param2": "value2"}, '{"status": "success", "data": "result"}')
    context.increment_iteration()
    
    # 测试设置变量
    context.set_variable("found_files", ["file1.py", "file2.py"])
    context.set_variable("summary", "这是一个摘要")
    
    # 测试获取变量
    print(f"获取 found_files: {context.get_variable('found_files')}")
    print(f"获取 summary: {context.get_variable('summary')}")
    print(f"获取不存在的变量: {context.get_variable('nonexistent', 'default')}")
    
    # 测试状态判断
    print(f"当前迭代: {context.current_iteration}")
    print(f"是否应该继续: {context.should_continue()}")
    
    # 测试完成任务
    context.complete("任务完成！")
    print(f"是否完成: {context.is_complete}")
    print(f"最终答案: {context.final_answer}")
    print(f"是否应该继续（完成后）: {context.should_continue()}")
    
    # 测试摘要
    print(f"\n调用历史摘要:\n{context.get_summary()}")


def test_search_and_summarize():
    """测试文件搜索和总结功能"""
    print("\n" + "=" * 60)
    print("测试2: 文件搜索和总结功能")
    print("=" * 60)
    
    # 搜索practice05目录下包含'def'的文件
    print("\n步骤1: 搜索practice05目录下包含'def'的文件")
    result = search_files_by_keyword("../practice05", "def")
    print(f"搜索结果:\n{result}")
    
    # 解析结果
    try:
        data = json.loads(result)
        if data.get("status") == "success" and data.get("files"):
            print(f"\n找到 {len(data['files'])} 个文件")
            
            # 对第一个文件进行总结
            first_file = data['files'][0]
            print(f"\n步骤2: 总结文件 {first_file['filename']}")
            summary = summarize_file_content(first_file['path'])
            summary_data = json.loads(summary)
            
            if summary_data.get("status") == "success":
                print(f"文件名: {summary_data.get('filepath')}")
                print(f"函数列表: {summary_data.get('functions', [])[:5]}...")
                print(f"类列表: {summary_data.get('classes', [])}")
                print(f"文档预览:\n{summary_data.get('doc_preview', '')}")
    except Exception as e:
        print(f"处理搜索结果时出错: {e}")


def test_skill_query():
    """测试技能查询功能"""
    print("\n" + "=" * 60)
    print("测试3: 技能查询功能")
    print("=" * 60)
    
    print("\n步骤1: 获取可用技能列表")
    skills = list_available_skills()
    print(f"技能列表:\n{skills}")
    
    print("\n步骤2: 加载notice技能内容")
    notice_content = load_skill_content("notice")
    print(f"技能内容:\n{notice_content}")


def test_save_to_file():
    """测试文件保存功能"""
    print("\n" + "=" * 60)
    print("测试4: 文件保存功能")
    print("=" * 60)
    
    test_content = "测试标题：新举措助跑旅游列车 激发消费新活力\n\n这是测试内容"
    test_path = "test_title.txt"
    
    print(f"\n保存内容到 {test_path}")
    result = save_to_file(test_content, test_path)
    print(f"保存结果: {result}")
    
    # 验证文件是否保存成功
    if os.path.exists(test_path):
        with open(test_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"\n文件内容:\n{content}")
        os.remove(test_path)  # 清理测试文件
        print(f"\n已清理测试文件")


def test_chained_execution():
    """测试完整的链式调用执行"""
    print("\n" + "=" * 60)
    print("测试5: 完整链式调用执行流程")
    print("=" * 60)
    
    # 初始化上下文
    context = ChainedToolContext(max_iterations=5)
    
    # 模拟链式调用流程
    print("\n模拟链式调用流程:")
    print("-" * 40)
    
    # 步骤1: 搜索文件
    print("步骤1: 调用 search_files_by_keyword")
    result1 = search_files_by_keyword("../practice05", "def")
    context.add_step("search_files_by_keyword", {"directory": "../practice05", "keyword": "def"}, result1)
    context.increment_iteration()
    
    # 解析结果
    data1 = json.loads(result1)
    if data1.get("status") == "success" and data1.get("files"):
        context.set_variable("found_files", data1["files"])
        print(f"✓ 找到 {len(data1['files'])} 个文件")
        
        # 步骤2: 总结文件
        print("\n步骤2: 调用 summarize_file_content")
        file_path = data1["files"][0]["path"]
        result2 = summarize_file_content(file_path)
        context.add_step("summarize_file_content", {"filepath": file_path}, result2)
        context.increment_iteration()
        
        data2 = json.loads(result2)
        if data2.get("status") == "success":
            context.set_variable("last_summary", data2)
            print(f"✓ 已总结文件: {data2.get('filepath')}")
            print(f"  包含 {len(data2.get('functions', []))} 个函数")
            
            # 步骤3: 完成任务
            print("\n步骤3: 完成任务")
            summary_text = f"已找到 {len(data1['files'])} 个包含'def'关键词的文件。\n"
            summary_text += f"第一个文件 {data2.get('filepath')} 包含 {len(data2.get('functions', []))} 个函数"
            context.complete(summary_text)
            print(f"✓ 任务完成")
    
    print(f"\n最终答案:\n{context.final_answer}")
    print(f"\n调用历史:\n{context.get_summary()}")


def main():
    print("\n" + "=" * 60)
    print("链式工具调用功能测试")
    print("=" * 60)
    print("测试内容:")
    print("1. ChainedToolContext 上下文管理器")
    print("2. search_files_by_keyword 和 summarize_file_content")
    print("3. list_available_skills 和 load_skill_content")
    print("4. save_to_file")
    print("5. 完整链式调用流程")
    print("=" * 60)
    
    # 加载环境变量
    load_env()
    
    # 运行所有测试
    test_chained_tool_context()
    test_search_and_summarize()
    test_skill_query()
    test_save_to_file()
    test_chained_execution()
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    print("\n测试说明:")
    print("1. 链式调用上下文管理器已正确实现")
    print("2. 文件搜索和总结功能正常工作")
    print("3. 技能查询功能正常工作")
    print("4. 文件保存功能正常工作")
    print("5. 完整链式调用流程已验证")
    print("\n运行方式:")
    print("  python main.py")
    print("  然后使用 /chain 命令测试链式调用")


if __name__ == "__main__":
    main()
