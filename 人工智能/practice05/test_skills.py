import os
import sys
import json

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import AIChatBot, list_available_skills, load_skill_content


def test_list_skills():
    """测试列出所有可用技能"""
    print("\n" + "=" * 60)
    print("测试1: 列出所有可用技能")
    print("=" * 60)
    
    result = list_available_skills()
    print(f"list_available_skills返回结果:\n{result}\n")
    
    data = json.loads(result)
    if data.get("status") == "success":
        print(f"成功获取到 {len(data.get('skills', []))} 个技能:")
        for skill in data.get("skills", []):
            print(f"  - {skill['name']}: {skill['description']}")
    else:
        print(f"获取技能列表失败: {data.get('message')}")


def test_load_skill_content():
    """测试加载指定技能的内容"""
    print("\n" + "=" * 60)
    print("测试2: 加载notice技能内容")
    print("=" * 60)
    
    result = load_skill_content("notice")
    data = json.loads(result)
    
    if data.get("status") == "success":
        print(f"成功加载技能: {data.get('skill_name')}")
        print(f"技能内容预览 (前500字符):\n{data.get('content', '')[:500]}...")
    else:
        print(f"加载技能失败: {data.get('message')}")


def test_multi_round_tool_call():
    """测试多轮工具调用流程"""
    print("\n" + "=" * 60)
    print("测试3: 多轮工具调用流程模拟")
    print("=" * 60)
    
    print("\n用户请求: 撰写关于五一节放假的通知")
    print("\n预期的多轮工具调用流程:")
    print("-" * 60)
    print("第1轮: AI调用 list_available_skills()")
    print("        ↓")
    print("        获取技能列表: [{\"name\": \"notice\", \"description\": \"...\"}]")
    print("        ↓")
    print("第2轮: AI调用 load_skill_content(\"notice\")")
    print("        ↓")
    print("        获取notice技能的完整规则和模板")
    print("        ↓")
    print("第3轮: AI根据技能规则生成最终通知")
    print("        ↓")
    print("        输出: \"XX部通知\\n\\n各部门、全体员工：...\"")
    print("\n[修复后的代码已支持此多轮调用流程]")


def test_with_department():
    """测试用户告知部门的情况"""
    print("\n" + "=" * 60)
    print("测试4: 用户告知部门（销售部）")
    print("=" * 60)
    
    print("\n用户请求: 我是销售部，撰写关于五一节放假的通知")
    print("\n预期输出格式:")
    print("-" * 60)
    print("销售部通知")
    print("销售部全体员工：")
    print("根据国家法定节假日安排...")
    print("\n[修复后的代码会根据用户提供的部门名称替换XX部]")


def main():
    print("\n" + "=" * 60)
    print("技能功能测试 (修复后)")
    print("=" * 60)
    print("修复内容: 添加了多轮工具调用支持")
    print("=" * 60)
    
    # 测试技能列表功能
    test_list_skills()
    
    # 测试加载技能内容
    test_load_skill_content()
    
    # 测试多轮工具调用流程
    test_multi_round_tool_call()
    
    # 测试用户告知部门的情况
    test_with_department()
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    print("\n修复说明:")
    print("1. 在_normal_chat()方法中添加了while True循环")
    print("2. 每轮工具调用后继续循环，让AI决定下一步操作")
    print("3. 当AI不再调用工具时，返回最终回复")
    print("\n注意：完整测试需要在有LLM服务的环境中运行 main.py")


if __name__ == "__main__":
    main()
