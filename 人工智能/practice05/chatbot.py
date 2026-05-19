import openai
from typing import List, Dict, Generator
import json
import os
import subprocess
import re


def load_env():
    """加载.env文件中的环境变量"""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key] = value


def list_available_skills() -> str:
    """
    读取skills目录下所有技能文件的YAML front matter，提取name和description字段
    
    Returns:
        JSON格式的技能列表
    """
    try:
        skills_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skills')
        
        if not os.path.exists(skills_dir):
            return json.dumps({
                "status": "error",
                "message": "skills目录不存在"
            }, ensure_ascii=False)
        
        skills = []
        
        # 遍历skills目录下的所有.md文件
        for filename in os.listdir(skills_dir):
            if filename.endswith('.md'):
                skill_path = os.path.join(skills_dir, filename)
                with open(skill_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 提取YAML front matter
                match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
                if match:
                    yaml_content = match.group(1)
                    
                    # 提取name和description字段
                    name_match = re.search(r'name:\s*(.+?)(?:\n|$)', yaml_content)
                    desc_match = re.search(r'description:\s*(.+?)(?:\n|$)', yaml_content)
                    
                    if name_match and desc_match:
                        skill_name = name_match.group(1).strip()
                        skill_desc = desc_match.group(1).strip()
                        skills.append({
                            "name": skill_name,
                            "description": skill_desc
                        })
        
        return json.dumps({
            "status": "success",
            "skills": skills
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        }, ensure_ascii=False)


def load_skill_content(skill_name: str) -> str:
    """
    加载指定技能的正文内容（YAML front matter之后的部分）
    
    Args:
        skill_name: 技能名称
    
    Returns:
        技能的正文内容
    """
    try:
        skills_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skills')
        
        # 查找匹配的技能文件
        for filename in os.listdir(skills_dir):
            if filename.endswith('.md'):
                skill_path = os.path.join(skills_dir, filename)
                with open(skill_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 提取YAML front matter
                match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
                if match:
                    yaml_content = match.group(1)
                    
                    # 检查name字段是否匹配
                    name_match = re.search(r'name:\s*(.+?)(?:\n|$)', yaml_content)
                    if name_match:
                        current_name = name_match.group(1).strip()
                        if current_name == skill_name:
                            # 提取正文内容（YAML front matter之后的部分）
                            body_content = content[match.end():].strip()
                            return json.dumps({
                                "status": "success",
                                "skill_name": skill_name,
                                "content": body_content
                            }, ensure_ascii=False)
        
        return json.dumps({
            "status": "error",
            "message": f"未找到技能: {skill_name}"
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        }, ensure_ascii=False)


class AIChatBot:
    """AI聊天机器人核心类"""

    # 压缩触发阈值
    COMPRESS_THRESHOLD_ROUNDS = 5  # 对话轮数阈值
    COMPRESS_THRESHOLD_LENGTH = 3000  # 上下文长度阈值（字符数）
    COMPRESS_KEEP_RATIO = 0.3  # 保留最近对话的比例

    def __init__(self, model="qwen/qwen3.5-9b"):
        """
        初始化聊天机器人

        Args:
            model: 使用的模型名称
        """
        # 加载环境变量
        load_env()
        
        # 配置LM Studio API
        self.base_url = os.getenv('BASE_URL', 'http://localhost:1234/v1')
        self.api_key = os.getenv('API_KEY', 'lm-studio')  # LM Studio不验证key

        # 聊天参数
        self.model = model
        self.temperature = 0.7
        self.max_tokens = 8192

        # 对话历史
        self.conversation = []

        # 可用的模型
        self.available_models = {
            "qwen": "qwen/qwen3.5-9b",
            "glm": "glm-4.6v-flash"
        }

        # 工具定义
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "anythingllm_query",
                    "description": "查询AnythingLLM文档仓库中的内容，当用户提到'文档仓库'、'文件仓库'或'仓库'时使用",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "message": {
                                "type": "string",
                                "description": "要查询的内容"
                            }
                        },
                        "required": ["message"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_available_skills",
                    "description": "获取所有可用的技能列表，包括技能名称和描述。当需要使用某个技能时，先调用此函数查看可用技能。",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "load_skill_content",
                    "description": "加载指定技能的完整内容，包括技能规则和使用说明。当需要使用某个技能时，调用此函数获取技能详情。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "skill_name": {
                                "type": "string",
                                "description": "技能名称"
                            }
                        },
                        "required": ["skill_name"]
                    }
                }
            }
        ]

        # 初始化客户端
        self.client = openai.OpenAI(
            base_url=self.base_url,
            api_key=self.api_key
        )

        # 获取可用技能列表
        skills_result = list_available_skills()
        skills_data = json.loads(skills_result)
        skills_list = skills_data.get("skills", []) if skills_data.get("status") == "success" else []

        # 构建技能JSON
        skills_json = json.dumps({"skills": skills_list}, ensure_ascii=False)

        # 添加系统提示
        system_prompt = f"""你是一个有帮助的AI助手。

可用技能列表：
{skills_json}

当用户需要撰写通知、修改通知、润色通知时，使用load_skill_content加载notice技能获取通知撰写规则。

当用户提到'文档仓库'、'文件仓库'或'仓库'时，使用anythingllm_query工具来查询相关内容。

技能调用流程：
1. 首先调用list_available_skills获取所有可用技能
2. 根据用户需求判断需要使用哪个技能
3. 调用load_skill_content加载该技能的完整内容
4. 按照技能规则执行任务

工具调用格式：
{{
  "toolcall": {{
    "thought": "思考过程",
    "name": "工具名称",
    "params": {{"参数名": "参数值"}}
  }}
}}
"""
        self.add_system_message(system_prompt)

    def add_system_message(self, content: str):
        """添加系统消息"""
        self.conversation.append({
            "role": "system",
            "content": content
        })

    def _get_conversation_length(self) -> int:
        """计算对话内容的总字符长度（不包括系统消息）"""
        total_length = 0
        for msg in self.conversation:
            if msg["role"] != "system":
                total_length += len(msg.get("content", ""))
        return total_length

    def _get_dialogue_rounds(self) -> int:
        """计算对话轮数（用户和助手的完整对话算一轮）"""
        user_count = sum(1 for msg in self.conversation if msg["role"] == "user")
        assistant_count = sum(1 for msg in self.conversation if msg["role"] == "assistant")
        return min(user_count, assistant_count)

    def _should_compress(self) -> bool:
        """判断是否需要压缩聊天记录"""
        rounds = self._get_dialogue_rounds()
        length = self._get_conversation_length()
        return rounds > self.COMPRESS_THRESHOLD_ROUNDS or length > self.COMPRESS_THRESHOLD_LENGTH

    def _compress_conversation(self) -> bool:
        """
        压缩聊天记录
        保留最近30%的原文，压缩前面70%的内容

        Returns:
            bool: 压缩是否成功
        """
        try:
            # 分离系统消息和普通对话
            system_messages = [msg for msg in self.conversation if msg["role"] == "system"]
            dialogue_messages = [msg for msg in self.conversation if msg["role"] != "system"]

            if len(dialogue_messages) < 3:
                return False

            # 计算需要保留和压缩的分界点
            keep_count = max(2, int(len(dialogue_messages) * self.COMPRESS_KEEP_RATIO))
            if keep_count % 2 != 0:
                keep_count += 1  # 确保保留完整的对话轮数

            # 分割对话：前面需要压缩的部分，后面保留的部分
            messages_to_compress = dialogue_messages[:-keep_count]
            messages_to_keep = dialogue_messages[-keep_count:]

            if not messages_to_compress:
                return False

            # 构建压缩提示
            compress_prompt = self._build_compress_prompt(messages_to_compress)

            # 调用LLM生成摘要
            summary = self._generate_summary(compress_prompt)

            if not summary:
                return False

            # 重建对话历史
            self.conversation = system_messages.copy()
            self.conversation.append({
                "role": "system",
                "content": f"【历史对话摘要】{summary}"
            })
            self.conversation.extend(messages_to_keep)

            return True

        except Exception as e:
            print(f"压缩对话失败: {e}")
            return False

    def _build_compress_prompt(self, messages: List[Dict]) -> str:
        """构建压缩提示词"""
        dialogue_text = ""
        for msg in messages:
            role = "用户" if msg["role"] == "user" else "AI"
            dialogue_text += f"{role}: {msg['content']}\n\n"

        prompt = f"""请对以下对话内容进行精炼总结，提取关键信息和核心要点：

{dialogue_text}

请用简洁的语言总结上述对话的主要内容，保留重要的上下文信息、用户的关键需求和AI给出的重要建议。总结控制在200字以内。"""

        return prompt

    def _generate_summary(self, prompt: str) -> str:
        """调用LLM生成摘要"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的对话总结助手，擅长提取对话的关键信息。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"生成摘要失败: {e}")
            return ""

    def chat(self, user_input: str, stream=False, auto_compress: bool = True) -> str:
        """
        与AI聊天

        Args:
            user_input: 用户输入
            stream: 是否使用流式输出
            auto_compress: 是否自动压缩过长的对话历史

        Returns:
            AI的回复
        """
        # 检查是否需要压缩
        if auto_compress and self._should_compress():
            print("\n[系统] 对话历史较长，正在进行智能压缩...")
            if self._compress_conversation():
                print("[系统] 对话压缩完成，已保留关键信息。\n")

        # 添加用户消息
        self.conversation.append({
            "role": "user",
            "content": user_input
        })

        try:
            if stream:
                return self._stream_chat()
            else:
                return self._normal_chat()
        except Exception as e:
            return f"错误: {str(e)}"

    def _normal_chat(self) -> str:
        """普通聊天模式"""
        # 支持多轮工具调用
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                tools=self.tools,
                tool_choice="auto"
            )

            # 检查是否有工具调用
            if response.choices[0].message.tool_calls:
                # 处理所有工具调用
                for tool_call in response.choices[0].message.tool_calls:
                    tool_name = tool_call.function.name
                    
                    if tool_name == "anythingllm_query":
                        # 提取参数
                        message = json.loads(tool_call.function.arguments).get("message")
                        # 调用工具
                        tool_result = self.anythingllm_query(message)
                        # 添加工具响应到对话历史
                        self.conversation.append({
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }]
                        })
                        # 添加工具结果到对话历史
                        self.conversation.append({
                            "role": "tool",
                            "content": tool_result,
                            "tool_call_id": tool_call.id
                        })
                        
                    elif tool_name == "list_available_skills":
                        # 调用list_available_skills函数
                        tool_result = list_available_skills()
                        # 添加工具响应到对话历史
                        self.conversation.append({
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }]
                        })
                        # 添加工具结果到对话历史
                        self.conversation.append({
                            "role": "tool",
                            "content": tool_result,
                            "tool_call_id": tool_call.id
                        })
                        
                    elif tool_name == "load_skill_content":
                        # 提取参数
                        skill_name = json.loads(tool_call.function.arguments).get("skill_name")
                        # 调用load_skill_content函数
                        tool_result = load_skill_content(skill_name)
                        # 添加工具响应到对话历史
                        self.conversation.append({
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }]
                        })
                        # 添加工具结果到对话历史
                        self.conversation.append({
                            "role": "tool",
                            "content": tool_result,
                            "tool_call_id": tool_call.id
                        })
                        
                    else:
                        tool_result = json.dumps({
                            "status": "error",
                            "message": f"未知的工具: {tool_name}"
                        }, ensure_ascii=False)
                        self.conversation.append({
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }]
                        })
                        self.conversation.append({
                            "role": "tool",
                            "content": tool_result,
                            "tool_call_id": tool_call.id
                        })
                
                # 继续循环，让AI决定是否需要更多工具调用或给出最终回复
                continue
            else:
                # 没有工具调用，返回最终回复
                ai_reply = response.choices[0].message.content
                self.conversation.append({
                    "role": "assistant",
                    "content": ai_reply
                })
                return ai_reply

    def _stream_chat(self) -> Generator[str, None, None]:
        """流式聊天模式 - 支持工具调用"""
        # 首先尝试非流式调用，检查是否需要工具调用
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.conversation,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            tools=self.tools,
            tool_choice="auto"
        )

        # 检查是否有工具调用
        if response.choices[0].message.tool_calls:
            # 有工具调用，使用普通模式处理
            result = self._handle_tool_calls(response.choices[0].message.tool_calls)
            # 将结果作为单个chunk返回
            yield result
        else:
            # 没有工具调用，使用流式输出
            stream_response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )

            full_reply = ""
            for chunk in stream_response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_reply += content
                    yield content

            # 将完整回复添加到历史记录
            self.conversation.append({
                "role": "assistant",
                "content": full_reply
            })

    def _handle_tool_calls(self, tool_calls) -> str:
        """处理工具调用并返回最终结果"""
        # 处理所有工具调用
        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            
            if tool_name == "anythingllm_query":
                message = json.loads(tool_call.function.arguments).get("message")
                tool_result = self.anythingllm_query(message)
                self.conversation.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": tool_call.function.arguments
                        }
                    }]
                })
                self.conversation.append({
                    "role": "tool",
                    "content": tool_result,
                    "tool_call_id": tool_call.id
                })
                
            elif tool_name == "list_available_skills":
                tool_result = list_available_skills()
                self.conversation.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": tool_call.function.arguments
                        }
                    }]
                })
                self.conversation.append({
                    "role": "tool",
                    "content": tool_result,
                    "tool_call_id": tool_call.id
                })
                
            elif tool_name == "load_skill_content":
                skill_name = json.loads(tool_call.function.arguments).get("skill_name")
                tool_result = load_skill_content(skill_name)
                self.conversation.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": tool_call.function.arguments
                        }
                    }]
                })
                self.conversation.append({
                    "role": "tool",
                    "content": tool_result,
                    "tool_call_id": tool_call.id
                })
                
            else:
                tool_result = json.dumps({
                    "status": "error",
                    "message": f"未知的工具: {tool_name}"
                }, ensure_ascii=False)
                self.conversation.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": tool_call.function.arguments
                        }
                    }]
                })
                self.conversation.append({
                    "role": "tool",
                    "content": tool_result,
                    "tool_call_id": tool_call.id
                })
        
        # 处理多轮工具调用
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                tools=self.tools,
                tool_choice="auto"
            )
            
            if response.choices[0].message.tool_calls:
                # 继续处理工具调用
                for tool_call in response.choices[0].message.tool_calls:
                    tool_name = tool_call.function.name
                    
                    if tool_name == "anythingllm_query":
                        message = json.loads(tool_call.function.arguments).get("message")
                        tool_result = self.anythingllm_query(message)
                    elif tool_name == "list_available_skills":
                        tool_result = list_available_skills()
                    elif tool_name == "load_skill_content":
                        skill_name = json.loads(tool_call.function.arguments).get("skill_name")
                        tool_result = load_skill_content(skill_name)
                    else:
                        tool_result = json.dumps({
                            "status": "error",
                            "message": f"未知的工具: {tool_name}"
                        }, ensure_ascii=False)
                    
                    self.conversation.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [{
                            "id": tool_call.id,
                            "type": "function",
                            "function": {
                                "name": tool_name,
                                "arguments": tool_call.function.arguments
                            }
                        }]
                    })
                    self.conversation.append({
                        "role": "tool",
                        "content": tool_result,
                        "tool_call_id": tool_call.id
                    })
                continue
            else:
                # 获取最终回复
                ai_reply = response.choices[0].message.content
                self.conversation.append({
                    "role": "assistant",
                    "content": ai_reply
                })
                return ai_reply

    def switch_model(self, model_key: str) -> bool:
        """
        切换模型

        Args:
            model_key: 模型键名 (qwen 或 glm)

        Returns:
            bool: 是否切换成功
        """
        if model_key in self.available_models:
            self.model = self.available_models[model_key]
            return True
        return False

    def get_available_models(self) -> List[str]:
        """获取可用模型列表"""
        return list(self.available_models.keys())

    def clear_history(self):
        """清空对话历史"""
        system_prompt = None
        for msg in self.conversation:
            if msg["role"] == "system":
                system_prompt = msg["content"]
                break

        self.conversation = []
        if system_prompt:
            self.add_system_message(system_prompt)

    def save_conversation(self, filename="conversation.json"):
        """保存对话历史到文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "model": self.model,
                    "temperature": self.temperature,
                    "max_tokens": self.max_tokens,
                    "conversation": self.conversation
                }, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False

    def load_conversation(self, filename="conversation.json"):
        """从文件加载对话历史"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.model = data.get("model", self.model)
                self.temperature = data.get("temperature", self.temperature)
                self.max_tokens = data.get("max_tokens", self.max_tokens)
                self.conversation = data.get("conversation", [])
            return True
        except Exception as e:
            print(f"加载失败: {e}")
            return False

    def get_stats(self) -> Dict:
        """获取对话统计信息"""
        user_msgs = sum(1 for msg in self.conversation if msg["role"] == "user")
        assistant_msgs = sum(1 for msg in self.conversation if msg["role"] == "assistant")

        return {
            "total_messages": len(self.conversation),
            "user_messages": user_msgs,
            "assistant_messages": assistant_msgs,
            "current_model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

    def set_parameters(self, temperature=None, max_tokens=None):
        """设置生成参数"""
        if temperature is not None:
            self.temperature = max(0.1, min(2.0, temperature))
        if max_tokens is not None:
            self.max_tokens = max(1, min(8192, max_tokens))

    def curl(self, url: str) -> str:
        """
        使用curl命令获取网页内容

        Args:
            url: 要访问的网页URL

        Returns:
            网页内容或错误信息
        """
        try:
            # 构建curl命令，添加适当的参数
            command = ["curl", "-s", "-L", "--location", url]
            
            # 执行命令并捕获输出（Python 3.6兼容）
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            stdout, stderr = process.communicate(timeout=30)  # 设置30秒超时
            
            # 处理编码
            try:
                stdout_str = stdout.decode('utf-8')
            except UnicodeDecodeError:
                stdout_str = stdout.decode('gbk', errors='replace')
            
            # 检查返回码
            if process.returncode == 0:
                return stdout_str
            else:
                try:
                    stderr_str = stderr.decode('utf-8')
                except UnicodeDecodeError:
                    stderr_str = stderr.decode('gbk', errors='replace')
                return f"错误: {stderr_str}"
        except Exception as e:
            return f"异常: {str(e)}"

    def anythingllm_query(self, message: str) -> str:
        """
        使用curl命令访问AnythingLLM的API接口

        Args:
            message: 要发送的查询消息

        Returns:
            API返回的内容或错误信息
        """
        try:
            # 从环境变量获取API密钥和工作区slug
            api_key = os.environ.get('ANYTHINGLLM_API_KEY')
            workspace_slug = os.environ.get('ANYTHINGLLM_WORKSPACE_SLUG')
            
            if not api_key or not workspace_slug:
                return json.dumps({
                    "status": "error", 
                    "message": "请在.env文件中配置ANYTHINGLLM_API_KEY和ANYTHINGLLM_WORKSPACE_SLUG"
                }, ensure_ascii=False)
            
            # 构建API URL
            url = f"http://localhost:3001/api/v1/workspace/{workspace_slug}/chat"
            
            # 构建请求数据
            payload = json.dumps({
                "message": message
            })
            
            # 构建curl命令
            curl_command = [
                "curl",
                "-X", "POST",
                url,
                "-H", f"Authorization: Bearer {api_key}",
                "-H", "Content-Type: application/json",
                "-d", payload
            ]
            
            # 执行curl命令
            result = subprocess.run(
                curl_command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=30
            )
            
            # 检查执行结果
            if result.returncode != 0:
                stderr_str = result.stderr.decode('utf-8', errors='replace') if result.stderr else ''
                return json.dumps({
                    "status": "error", 
                    "message": f"curl命令执行失败: {stderr_str}"
                }, ensure_ascii=False)
            
            # 解析响应
            try:
                stdout_str = result.stdout.decode('utf-8', errors='replace') if isinstance(result.stdout, bytes) else result.stdout
                response_data = json.loads(stdout_str)
                return json.dumps({
                    "status": "success", 
                    "data": response_data
                }, ensure_ascii=False)
            except json.JSONDecodeError:
                stdout_str = result.stdout.decode('utf-8', errors='replace') if isinstance(result.stdout, bytes) else result.stdout
                return json.dumps({
                    "status": "error", 
                    "message": f"响应解析失败: {stdout_str}"
                }, ensure_ascii=False)
        except Exception as e:
            return json.dumps({
                "status": "error", 
                "message": str(e)
            }, ensure_ascii=False)
