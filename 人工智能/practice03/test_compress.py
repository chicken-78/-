from chatbot import AIChatBot

# 创建机器人实例
bot = AIChatBot()

print("测试聊天记录压缩功能...")
print("=" * 50)

# 测试1: 对话轮数超过阈值
def test_rounds_compression():
    print("\n测试1: 对话轮数超过阈值")
    print("-" * 30)
    
    # 清空历史
    bot.clear_history()
    
    # 模拟6轮对话
    for i in range(1, 7):
        user_input = f"这是第{i}轮对话的内容，测试对话轮数超过阈值后是否会自动压缩"
        print(f"用户: {user_input}")
        # 生成一个简单的回复
        bot.conversation.append({"role": "assistant", "content": f"这是第{i}轮对话的回复"})
    
    # 检查是否需要压缩
    rounds = bot._get_dialogue_rounds()
    length = bot._get_conversation_length()
    print(f"\n对话轮数: {rounds}")
    print(f"上下文长度: {length}")
    print(f"是否需要压缩: {bot._should_compress()}")
    
    # 触发压缩
    if bot._should_compress():
        print("\n触发压缩...")
        success = bot._compress_conversation()
        print(f"压缩结果: {'成功' if success else '失败'}")
        print(f"压缩后对话轮数: {bot._get_dialogue_rounds()}")
        print(f"压缩后上下文长度: {bot._get_conversation_length()}")

# 测试2: 上下文长度超过阈值
def test_length_compression():
    print("\n\n测试2: 上下文长度超过阈值")
    print("-" * 30)
    
    # 清空历史
    bot.clear_history()
    
    # 生成一个长对话
    long_content = "a" * 1000  # 1000个字符
    
    # 添加3轮对话，每轮2000字符，总长度6000字符
    for i in range(1, 4):
        user_input = f"第{i}轮对话: " + long_content
        print(f"用户: 第{i}轮对话 (长度: {len(user_input)}字符)")
        bot.conversation.append({"role": "user", "content": user_input})
        bot.conversation.append({"role": "assistant", "content": f"第{i}轮回复: " + long_content})
    
    # 检查是否需要压缩
    rounds = bot._get_dialogue_rounds()
    length = bot._get_conversation_length()
    print(f"\n对话轮数: {rounds}")
    print(f"上下文长度: {length}")
    print(f"是否需要压缩: {bot._should_compress()}")
    
    # 触发压缩
    if bot._should_compress():
        print("\n触发压缩...")
        success = bot._compress_conversation()
        print(f"压缩结果: {'成功' if success else '失败'}")
        print(f"压缩后对话轮数: {bot._get_dialogue_rounds()}")
        print(f"压缩后上下文长度: {bot._get_conversation_length()}")

# 运行测试
test_rounds_compression()
test_length_compression()

print("\n" + "=" * 50)
print("测试完成！")
