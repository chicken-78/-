import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 确保设置正确的环境变量
os.environ["OPENAI_API_KEY"] = "lm-studio"
os.environ["OPENAI_BASE_URL"] = "http://localhost:1234/v1"

from chatbot import (
    AIChatBot,
    save_to_file,
    search_files_by_keyword
)


def test_full_chain():
    """测试完整链式调用流程"""
    print("=" * 60)
    print("测试完整链式调用流程")
    print("=" * 60)
    
    # 定义目标路径
    target_dir = r"C:\Users\lufer\PycharmProjects\人工智能\人工智能\practice06"
    print(f"\n目标保存目录: {target_dir}")
    
    # 测试1: 直接保存文件到目标路径
    print("\n\n测试1: 直接保存文件")
    print("-" * 40)
    
    test_content = "测试保存内容"
    test_filename = "test_direct.txt"
    test_path = os.path.join(target_dir, test_filename)
    
    # 删除旧文件
    if os.path.exists(test_path):
        os.remove(test_path)
        print(f"已删除旧文件: {test_path}")
    
    result = save_to_file(test_content, test_filename)
    print(f"保存结果: {result}")
    
    # 验证文件
    if os.path.exists(test_path):
        with open(test_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"✓ 文件存在，内容: '{content}'")
    else:
        print("✗ 文件不存在！")
    
    # 测试2: 使用绝对路径保存
    print("\n\n测试2: 使用绝对路径保存")
    print("-" * 40)
    
    abs_filename = os.path.join(target_dir, "test_absolute.txt")
    
    # 删除旧文件
    if os.path.exists(abs_filename):
        os.remove(abs_filename)
    
    result = save_to_file("绝对路径测试内容", abs_filename)
    print(f"保存结果: {result}")
    
    if os.path.exists(abs_filename):
        with open(abs_filename, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"✓ 文件存在，内容: '{content}'")
    else:
        print("✗ 文件不存在！")
    
    # 测试3: 搜索文件功能
    print("\n\n测试3: 文件搜索功能")
    print("-" * 40)
    
    result = search_files_by_keyword("practice05", "def")
    data = json.loads(result)
    if data.get("status") == "success":
        print(f"✓ 搜索成功，找到 {data.get('count', 0)} 个文件")
    else:
        print(f"✗ 搜索失败: {data.get('message')}")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    test_full_chain()
