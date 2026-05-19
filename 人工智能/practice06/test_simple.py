import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import (
    search_files_by_keyword,
    summarize_file_content,
    load_skill_content,
    save_to_file,
    load_env
)


def main():
    print("=" * 60)
    print("链式工具调用功能测试")
    print("=" * 60)
    
    # 加载环境变量
    load_env()
    
    # 测试1: 文件搜索
    print("\n测试1: 文件搜索")
    print("-" * 40)
    result = search_files_by_keyword("practice05", "def")
    print("搜索结果:", result[:500], "..." if len(result) > 500 else "")
    
    # 测试2: 技能查询
    print("\n\n测试2: 技能查询")
    print("-" * 40)
    result = load_skill_content("notice")
    print("技能内容:", result[:500], "..." if len(result) > 500 else "")
    
    # 测试3: 文件保存
    print("\n\n测试3: 文件保存")
    print("-" * 40)
    title = "新举措助跑旅游列车 激发消费新活力"
    result = save_to_file(title, "title.txt")
    print("保存结果:", result)
    
    # 验证文件
    if os.path.exists("title.txt"):
        with open("title.txt", 'r', encoding='utf-8') as f:
            content = f.read()
        print("文件内容:", content)
        os.remove("title.txt")
        print("已清理测试文件")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
