import sys
from chatbot import AIChatBot
import gradio as gr


def run_cli():
    """运行命令行界面"""
    bot = AIChatBot()

    print("=== AI聊天机器人 (基于LM Studio) ===")
    print("支持的命令:")
    print("  /help 或 /h     - 显示帮助")
    print("  /models 或 /m  - 显示可用模型")
    print("  /switch [模型] - 切换模型 (qwen)")
    print("  /params        - 查看当前参数")
    print("  /set [参数]    - 设置参数 (例如: /set temperature 0.8)")
    print("  /save          - 保存对话")
    print("  /load          - 加载对话")
    print("  /clear 或 /c   - 清空对话历史")
    print("  /stats 或 /s   - 查看统计")
    print("  /compress      - 手动压缩对话历史")
    print("  /status        - 查看对话状态（轮数/长度）")
    print("  /curl [URL]    - 使用curl访问网页并返回内容")
    print("  /anythingllm [查询] - 查询AnythingLLM文档仓库")
    print("  /chain [请求]  - 使用链式工具调用执行复杂任务")
    print("  /quit 或 /q    - 退出")
    print("  /web           - 启动Web界面")
    print("=" * 40)

    while True:
        try:
            user_input = input("\n你: ").strip()

            if not user_input:
                continue

            # 处理命令
            if user_input.startswith("/"):
                if user_input.lower() in ["/quit", "/q", "/exit"]:
                    print("再见！")
                    break

                elif user_input.lower() in ["/help", "/h"]:
                    print("\n可用命令:")
                    print("  /help 或 /h     - 显示帮助")
                    print("  /models 或 /m  - 显示可用模型")
                    print("  /switch [模型] - 切换模型 (qwen/glm)")
                    print("  /params        - 查看当前参数")
                    print("  /set [参数]    - 设置参数")
                    print("  /save          - 保存对话")
                    print("  /load          - 加载对话")
                    print("  /clear 或 /c   - 清空对话历史")
                    print("  /stats 或 /s   - 查看统计")
                    print("  /compress      - 手动压缩对话历史")
                    print("  /status        - 查看对话状态（轮数/长度）")
                    print("  /curl [URL]    - 使用curl访问网页并返回内容")
                    print("  /anythingllm [查询] - 查询AnythingLLM文档仓库")
                    print("  /quit 或 /q    - 退出")
                    print("  /web           - 启动Web界面")

                elif user_input.lower() in ["/models", "/m"]:
                    models = bot.get_available_models()
                    print("可用模型:")
                    for model in models:
                        if model in bot.model:
                            print(f"  {model} ✓ (当前使用)")
                        else:
                            print(f"  {model}")

                elif user_input.lower().startswith("/switch"):
                    parts = user_input.split()
                    if len(parts) > 1:
                        if bot.switch_model(parts[1]):
                            print(f"✓ 已切换到模型: {bot.model}")
                        else:
                            print(f"✗ 模型 '{parts[1]}' 不存在")
                    else:
                        print("使用方法: /switch [qwen|glm]")

                elif user_input.lower() in ["/params", "/p"]:
                    stats = bot.get_stats()
                    print(f"当前模型: {stats['current_model']}")
                    print(f"温度: {stats['temperature']}")
                    print(f"最大令牌数: {stats['max_tokens']}")

                elif user_input.lower().startswith("/set"):
                    parts = user_input.split()
                    if len(parts) >= 3:
                        param = parts[1].lower()
                        value = parts[2]

                        try:
                            if param in ["temp", "temperature"]:
                                temp = float(value)
                                bot.set_parameters(temperature=temp)
                                print(f"✓ 温度已设置为: {temp}")
                            elif param in ["tokens", "maxtokens"]:
                                tokens = int(value)
                                bot.set_parameters(max_tokens=tokens)
                                print(f"✓ 最大令牌数已设置为: {tokens}")
                            else:
                                print("支持的参数: temperature, maxtokens")
                        except ValueError:
                            print("✗ 参数值无效")
                    else:
                        print("使用方法: /set [temperature|maxtokens] [值]")

                elif user_input.lower() in ["/save"]:
                    if bot.save_conversation():
                        print("✓ 对话已保存到 conversation.json")
                    else:
                        print("✗ 保存失败")

                elif user_input.lower() in ["/load"]:
                    if bot.load_conversation():
                        print("✓ 已从 conversation.json 加载对话")
                    else:
                        print("✗ 加载失败，文件可能不存在")

                elif user_input.lower() in ["/clear", "/c"]:
                    bot.clear_history()
                    print("✓ 对话历史已清空")

                elif user_input.lower() in ["/stats", "/s"]:
                    stats = bot.get_stats()
                    print(f"总消息数: {stats['total_messages']}")
                    print(f"用户消息: {stats['user_messages']}")
                    print(f"AI消息: {stats['assistant_messages']}")
                    print(f"当前模型: {stats['current_model']}")

                elif user_input.lower() in ["/compress"]:
                    if bot._compress_conversation():
                        print("✓ 对话历史已压缩")
                    else:
                        print("✗ 压缩失败，对话历史可能过短")

                elif user_input.lower() in ["/status"]:
                    rounds = bot._get_dialogue_rounds()
                    length = bot._get_conversation_length()
                    print(f"对话轮数: {rounds} / {bot.COMPRESS_THRESHOLD_ROUNDS} (阈值)")
                    print(f"上下文长度: {length} / {bot.COMPRESS_THRESHOLD_LENGTH} 字符 (阈值)")
                    if bot._should_compress():
                        print("状态: ⚠️ 建议压缩对话历史")
                    else:
                        print("状态: ✓ 对话历史正常")

                elif user_input.lower() in ["/web"]:
                    print("正在启动Web界面...")
                    run_web()
                    break

                elif user_input.lower().startswith("/curl"):
                    parts = user_input.split()
                    if len(parts) > 1:
                        url = parts[1]
                        print(f"正在访问: {url}")
                        content = bot.curl(url)
                        # 限制输出长度，避免过多内容
                        if len(content) > 1000:
                            print(f"获取到的内容 (前1000字符):\n{content[:1000]}...")
                        else:
                            print(f"获取到的内容:\n{content}")
                    else:
                        print("使用方法: /curl [URL]")

                elif user_input.lower().startswith("/anythingllm"):
                    parts = user_input.split()
                    if len(parts) > 1:
                        message = ' '.join(parts[1:])
                        print(f"正在查询AnythingLLM: {message}")
                        content = bot.anythingllm_query(message)
                        # 限制输出长度，避免过多内容
                        if len(content) > 1000:
                            print(f"获取到的内容 (前1000字符):\n{content[:1000]}...")
                        else:
                            print(f"获取到的内容:\n{content}")
                    else:
                        print("使用方法: /anythingllm [查询内容]")

                elif user_input.lower().startswith("/chain"):
                    parts = user_input.split()
                    if len(parts) > 1:
                        message = ' '.join(parts[1:])
                        print(f"正在执行链式工具调用: {message}")
                        print("----------------------------------------")
                        result = bot.execute_chained_tool_call(message, max_iterations=10)
                        print("----------------------------------------")
                        print(f"最终结果:\n{result}")
                    else:
                        print("使用方法: /chain [请求内容]")
                        print("示例:")
                        print("  /chain 查找 practice05 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容")
                        print("  /chain 我想了解notice技能的详细规则")
                        print("  /chain 访问 http://example.com 并提取页面标题，保存到title.txt")

                else:
                    print("未知命令，输入 /help 查看帮助")

                continue

            # 处理普通聊天
            print("AI: ", end="", flush=True)

            # 流式输出
            full_reply = ""
            for chunk in bot.chat(user_input, stream=True):
                print(chunk, end="", flush=True)
                full_reply += chunk

            print()  # 换行

        except KeyboardInterrupt:
            print("\n\n输入 /quit 退出程序")
        except EOFError:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}")


def run_web():
    """启动Web界面"""
    bot = AIChatBot()

    def chat_with_bot(message, history):
        """处理聊天"""
        response = ""
        for chunk in bot.chat(message, stream=True):
            response += chunk
        return response

    def clear_chat():
        """清空聊天"""
        bot.clear_history()
        return []

    with gr.Blocks(title="AI聊天机器人") as demo:
        gr.Markdown("# 🤖 AI聊天机器人")
        gr.Markdown("基于LM Studio的本地AI聊天机器人")

        chatbot = gr.Chatbot(label="对话")
        msg = gr.Textbox(label="输入消息", placeholder="输入消息后按回车发送...")

        with gr.Row():
            submit_btn = gr.Button("发送", variant="primary")
            clear_btn = gr.Button("清空")
            save_btn = gr.Button("保存对话")
            load_btn = gr.Button("加载对话")
            compress_btn = gr.Button("压缩历史", variant="secondary")

        with gr.Accordion("⚙️ 设置", open=False):
            with gr.Row():
                model_dropdown = gr.Dropdown(
                    choices=bot.get_available_models(),
                    value=bot.model,
                    label="选择模型"
                )
                temperature_slider = gr.Slider(
                    0.1, 2.0, value=bot.temperature, step=0.1,
                    label="温度 (Temperature)"
                )
                max_tokens_slider = gr.Slider(
                    1, 8192, value=bot.max_tokens, step=1,
                    label="最大令牌数"
                )

            with gr.Row():
                system_prompt = gr.Textbox(
                    value="你是一个有帮助的AI助手。",
                    label="系统提示词",
                    lines=3
                )

        # 对话状态显示
        with gr.Row():
            status_text = gr.Textbox(
                label="对话状态",
                value="对话轮数: 0 / 5 | 上下文长度: 0 / 4096 字符",
                interactive=False
            )
            compress_status = gr.Textbox(
                label="压缩状态",
                value="未压缩",
                interactive=False
            )

        # 事件处理
        def respond(message, chat_history):
            """响应函数"""
            # 检查是否需要压缩（在流式输出前）
            compress_msg = ""
            if bot._should_compress():
                compress_msg = "[系统] 对话历史较长，正在进行智能压缩...\n"
                if bot._compress_conversation():
                    compress_msg += "[系统] 对话压缩完成，已保留关键信息。\n\n"
                else:
                    compress_msg = ""

            bot_response = compress_msg
            for chunk in bot.chat(message, stream=True, auto_compress=False):  # 已经在上面处理了压缩
                bot_response += chunk
            chat_history.append((message, bot_response))

            # 更新状态显示
            rounds = bot._get_dialogue_rounds()
            length = bot._get_conversation_length()
            status = f"对话轮数: {rounds} / {bot.COMPRESS_THRESHOLD_ROUNDS} | 上下文长度: {length} / {bot.COMPRESS_THRESHOLD_LENGTH} 字符"
            compress_state = "建议压缩" if bot._should_compress() else "正常"

            return "", chat_history, status, compress_state

        msg.submit(respond, [msg, chatbot], [msg, chatbot, status_text, compress_status])
        submit_btn.click(respond, [msg, chatbot], [msg, chatbot, status_text, compress_status])

        def save_conversation():
            bot.save_conversation()
            return "对话已保存！"

        def load_conversation():
            if bot.load_conversation():
                # 更新状态显示
                rounds = bot._get_dialogue_rounds()
                length = bot._get_conversation_length()
                status = f"对话轮数: {rounds} / {bot.COMPRESS_THRESHOLD_ROUNDS} | 上下文长度: {length} / {bot.COMPRESS_THRESHOLD_LENGTH} 字符"
                compress_state = "建议压缩" if bot._should_compress() else "正常"
                return "对话已加载！", status, compress_state
            return "加载失败，文件可能不存在", "", ""

        def compress_conversation():
            if bot._compress_conversation():
                rounds = bot._get_dialogue_rounds()
                length = bot._get_conversation_length()
                status = f"对话轮数: {rounds} / {bot.COMPRESS_THRESHOLD_ROUNDS} | 上下文长度: {length} / {bot.COMPRESS_THRESHOLD_LENGTH} 字符"
                return "✓ 对话历史已压缩", status, "已压缩"
            return "✗ 压缩失败，对话历史可能过短", "", ""

        def update_status():
            rounds = bot._get_dialogue_rounds()
            length = bot._get_conversation_length()
            status = f"对话轮数: {rounds} / {bot.COMPRESS_THRESHOLD_ROUNDS} | 上下文长度: {length} / {bot.COMPRESS_THRESHOLD_LENGTH} 字符"
            compress_state = "建议压缩" if bot._should_compress() else "正常"
            return status, compress_state

        clear_btn.click(
            lambda: ([], []),
            outputs=[chatbot, msg]
        ).then(clear_chat, outputs=[]).then(update_status, outputs=[status_text, compress_status])

        save_btn.click(save_conversation)
        load_btn.click(load_conversation, outputs=[gr.Textbox(label="加载状态", visible=False), status_text, compress_status])

        compress_btn.click(compress_conversation, outputs=[gr.Textbox(label="压缩结果", visible=False), status_text, compress_status])

        def update_model(model_name):
            for key, value in bot.available_models.items():
                if value == model_name:
                    bot.switch_model(key)
                    break
            return f"已切换到: {model_name}"

        model_dropdown.change(update_model, model_dropdown)
        temperature_slider.change(lambda temp: bot.set_parameters(temperature=temp), temperature_slider)
        max_tokens_slider.change(lambda tokens: bot.set_parameters(max_tokens=tokens), max_tokens_slider)

    demo.launch()


if __name__ == "__main__":
    # 检查参数，决定运行CLI还是Web界面
    if len(sys.argv) > 1 and sys.argv[1] == "--web":
        run_web()
    else:
        run_cli()