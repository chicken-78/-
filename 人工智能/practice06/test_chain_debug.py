import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import (
    AIChatBot,
    save_to_file,
    load_env
)


def test_chain_debug():
    """调试链式调用流程"""
    print("=" * 60)
    print("链式调用调试测试")
    print("=" * 60)
    
    # 加载环境变量
    load_env()
    
    # 创建聊天机器人实例
    bot = AIChatBot()
    
    # 测试链式调用
    user_request = "访问 http://163.com/news/article/KRGTR2H0000189FH.html 并提取页面标题，保存到title.txt"
    
    print(f"\n用户请求: {user_request}")
    print("-" * 40)
    
    try:
        result = bot.execute_chained_tool_call(user_request, max_iterations=5)
        print(f"\n最终结果:\n{result}")
        
        # 检查文件是否创建
        title_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "title.txt")
        print(f"\n检查文件: {title_path}")
        if os.path.exists(title_path):
            with open(title_path, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"文件内容: '{content}'")
            print(f"文件大小: {len(content)} 字节")
        else:
            print("文件不存在！")
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()


def test_direct_save():
    """直接测试文件保存功能"""
    print("\n\n" + "=" * 60)
    print("直接测试文件保存功能")
    print("=" * 60)
    
    test_content = "测试标题：新举措助跑旅游列车 激发消费新活力"
    test_path = "title.txt"
    
    print(f"\n保存内容: '{test_content}'")
    print(f"保存路径: {test_path}")
    
    result = save_to_file(test_content, test_path)
    print(f"保存结果: {result}")
    
    # 检查文件
    if os.path.exists(test_path):
        with open(test_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"\n文件内容: '{content}'")
        print(f"文件大小: {len(content)} 字节")
    else:
        print("文件不存在！")


if __name__ == "__main__":
    # 先测试直接保存
    test_direct_save()
    
    # 再测试链式调用
    test_chain_debug()  # 取消注释以测试完整链式调用
