from chatbot import AIChatBot

# 创建机器人实例
bot = AIChatBot()

print("测试AnythingLLM查询功能...")
print("=" * 50)

# 测试1: 直接调用anythingllm_query方法
def test_direct_query():
    print("\n测试1: 直接调用anythingllm_query方法")
    print("-" * 30)
    
    test_message = "测试AnythingLLM查询功能"
    print(f"查询内容: {test_message}")
    
    result = bot.anythingllm_query(test_message)
    print(f"\n查询结果:")
    if len(result) > 500:
        print(f"{result[:500]}...")
    else:
        print(result)

# 测试2: 通过聊天触发工具调用
def test_chat_trigger():
    print("\n\n测试2: 通过聊天触发工具调用")
    print("-" * 30)
    
    # 清空历史
    bot.clear_history()
    
    # 发送包含"仓库"关键词的消息
    user_input = "文档仓库中有什么内容？"
    print(f"用户输入: {user_input}")
    
    # 模拟聊天
    response = bot.chat(user_input, stream=False)
    print(f"\nAI回复:")
    print(response)

# 运行测试
test_direct_query()
test_chat_trigger()

print("\n" + "=" * 50)
print("测试完成！")
