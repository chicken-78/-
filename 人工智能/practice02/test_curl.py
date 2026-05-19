from chatbot import AIChatBot

# 创建机器人实例
bot = AIChatBot()

# 测试curl功能
print("测试curl功能...")
url = "https://www.example.com"
print(f"访问URL: {url}")

content = bot.curl(url)
print("\n获取到的内容 (前500字符):")
print(content[:500])
print("...")
print(f"\n内容长度: {len(content)} 字符")
