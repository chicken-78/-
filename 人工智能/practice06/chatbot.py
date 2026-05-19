import openai
from typing import List, Dict, Generator, Optional
import json
import os
import subprocess
import re
import fnmatch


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


def search_files_by_keyword(directory: str, keyword: str) -> str:
    """
    搜索指定目录下包含关键词的文件
    
    Args:
        directory: 要搜索的目录
        keyword: 搜索的关键词
    
    Returns:
        JSON格式的搜索结果
    """
    try:
        # 获取当前脚本所在目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 尝试多种路径解析方式
        paths_to_try = [
            directory,  # 原始路径
            os.path.join(script_dir, directory),  # 相对于脚本目录
            os.path.join(os.path.dirname(script_dir), directory),  # 相对于父目录
            os.path.abspath(directory)  # 绝对路径
        ]
        
        actual_dir = None
        for path in paths_to_try:
            if os.path.exists(path):
                actual_dir = path
                break
        
        if not actual_dir:
            return json.dumps({
                "status": "error",
                "message": f"目录不存在: {directory} (已尝试: {', '.join(paths_to_try)})"
            }, ensure_ascii=False)
        
        result = []
        for root, dirs, files in os.walk(actual_dir):
            for filename in files:
                if filename.endswith('.py'):
                    filepath = os.path.join(root, filename)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                            if keyword in content:
                                result.append({
                                    "filename": filename,
                                    "path": filepath,
                                    "matches": content.count(keyword)
                                })
                    except Exception as e:
                        continue
        
        return json.dumps({
            "status": "success",
            "files": result,
            "count": len(result)
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        }, ensure_ascii=False)


def summarize_file_content(filepath: str) -> str:
    """
    总结文件的主要内容
    
    Args:
        filepath: 文件路径
    
    Returns:
        JSON格式的总结结果
    """
    try:
        if not os.path.exists(filepath):
            return json.dumps({
                "status": "error",
                "message": f"文件不存在: {filepath}"
            }, ensure_ascii=False)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取函数定义
        functions = []
        function_pattern = r'def\s+(\w+)\s*\('
        matches = re.findall(function_pattern, content)
        for func_name in matches:
            if func_name:
                functions.append(func_name)
        
        # 提取类定义
        classes = []
        class_pattern = r'class\s+(\w+)'
        class_matches = re.findall(class_pattern, content)
        for class_name in class_matches:
            if class_name:
                classes.append(class_name)
        
        # 提取文件开头的注释/文档
        lines = content.split('\n')
        doc_lines = []
        for line in lines[:20]:
            if line.startswith('#') or line.startswith('"""') or line.startswith("'''"):
                doc_lines.append(line.strip())
        
        return json.dumps({
            "status": "success",
            "filepath": filepath,
            "functions": functions,
            "classes": classes,
            "doc_preview": '\n'.join(doc_lines)[:200],
            "content_length": len(content)
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        }, ensure_ascii=False)


def save_to_file(content: str, filepath: str) -> str:
    """
    将内容保存到指定文件
    
    Args:
        content: 要保存的内容
        filepath: 文件路径
    
    Returns:
        JSON格式的保存结果
    """
    try:
        # 获取当前脚本所在目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 如果是相对路径，转换为绝对路径
        if not os.path.isabs(filepath):
            filepath = os.path.join(script_dir, filepath)
        
        # 确保目录存在
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return json.dumps({
            "status": "success",
            "message": f"内容已成功保存到文件: {filepath}",
            "content_length": len(content)
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        }, ensure_ascii=False)


class ChainedToolContext:
    """链式工具调用上下文管理器"""
    
    def __init__(self, max_iterations: int = 10):
        """
        初始化链式调用上下文
        
        Args:
            max_iterations: 最大迭代次数，防止无限循环
        """
        self.max_iterations = max_iterations
        self.current_iteration = 0
        self.steps = []
        self.variables = {}
        self.is_complete = False
        self.final_answer = None
    
    def add_step(self, tool_name: str, arguments: dict, result: str):
        """
        记录一步工具调用
        
        Args:
            tool_name: 工具名称
            arguments: 调用参数
            result: 调用结果
        """
        step = {
            "iteration": self.current_iteration,
            "tool_name": tool_name,
            "arguments": arguments,
            "result": result,
            "timestamp": self.current_iteration
        }
        self.steps.append(step)
    
    def set_variable(self, name: str, value):
        """设置中间变量"""
        self.variables[name] = value
    
    def get_variable(self, name: str, default=None):
        """获取中间变量"""
        return self.variables.get(name, default)
    
    def increment_iteration(self):
        """增加迭代次数"""
        self.current_iteration += 1
    
    def should_continue(self) -> bool:
        """判断是否应该继续迭代"""
        return self.current_iteration < self.max_iterations and not self.is_complete
    
    def complete(self, answer: str):
        """标记任务完成"""
        self.is_complete = True
        self.final_answer = answer
    
    def get_summary(self) -> str:
        """获取调用历史摘要"""
        summary = []
        for step in self.steps:
            summary.append(f"步骤{step['iteration']}: {step['tool_name']}({step['arguments']}) -> 结果长度: {len(str(step['result']))}")
        return '\n'.join(summary)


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
            },
            {
                "type": "function",
                "function": {
                    "name": "search_files_by_keyword",
                    "description": "搜索指定目录下包含关键词的文件，返回匹配的文件列表。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "directory": {
                                "type": "string",
                                "description": "要搜索的目录路径"
                            },
                            "keyword": {
                                "type": "string",
                                "description": "搜索的关键词"
                            }
                        },
                        "required": ["directory", "keyword"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "summarize_file_content",
                    "description": "总结指定文件的主要内容，包括函数定义、类定义和文档。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filepath": {
                                "type": "string",
                                "description": "文件路径"
                            }
                        },
                        "required": ["filepath"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "save_to_file",
                    "description": "将内容保存到指定文件。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "要保存的内容"
                            },
                            "filepath": {
                                "type": "string",
                                "description": "文件路径"
                            }
                        },
                        "required": ["content", "filepath"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "curl",
                    "description": "使用curl命令获取网页内容。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "要访问的网页URL"
                            }
                        },
                        "required": ["url"]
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

        # 添加系统提示（包含链式调用规则）
        system_prompt = f"""你是一个拥有多种工具调用能力的AI助手，支持链式工具调用（Chained Tool Calls）。

可用技能列表：
{skills_json}

可用工具列表：
1. anythingllm_query - 查询AnythingLLM文档仓库
2. list_available_skills - 获取所有可用技能列表
3. load_skill_content - 加载指定技能的完整内容
4. search_files_by_keyword - 搜索目录下包含关键词的文件
5. summarize_file_content - 总结文件内容
6. save_to_file - 将内容保存到文件，参数：content(要保存的内容), filepath(文件路径)
7. curl - 获取网页内容，参数：url(网页地址)

链式调用规则：
- 你可以将前一个工具的输出作为后一个工具的输入参数
- 根据中间结果自主决定下一步操作
- 支持多步推理和多工具协作完成复杂任务
- **必须实际调用工具完成任务，不能凭空回答**

链式调用示例：
示例1（文件处理）：
1. 调用 search_files_by_keyword(directory="practice05", keyword="def") 查找文件
2. 对找到的文件调用 summarize_file_content(filepath="xxx") 进行总结
3. 根据总结结果给出最终回答

示例2（网页处理）：
1. 调用 curl(url="http://example.com") 获取网页内容
2. 从结果中提取标题信息（不需要调用工具）
3. 调用 save_to_file(content="提取的标题", filepath="title.txt") 保存结果
4. 给出最终回答

示例3（技能查询）：
1. 调用 list_available_skills() 获取技能列表
2. 调用 load_skill_content(skill_name="notice") 加载技能
3. 根据技能规则给出回答

输出格式要求：
当你决定完成任务时，请按照以下JSON格式输出：
{{"done": true, "answer": "最终回答内容"}}

当你决定调用工具时，请按照以下JSON格式输出：
{{"done": false, "tool_call": {{"name": "工具名称", "arguments": {{"参数名": "参数值"}}}}}}

重要提示：
- 如果用户要求"保存"、"写入文件"等操作，**必须调用 save_to_file 工具**
- 如果用户要求"访问网页"、"获取网页内容"等，**必须调用 curl 工具**
- 如果用户要求"搜索文件"、"查找文件"等，**必须调用 search_files_by_keyword 工具**
- 不要假设你已经知道结果，必须通过工具调用来获取真实数据

请直接输出JSON格式，不要包含其他内容。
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

    def build_analysis_prompt(self, user_request: str, context: ChainedToolContext) -> str:
        """
        构建分析提示词
        
        Args:
            user_request: 用户原始请求
            context: 链式调用上下文
            
        Returns:
            分析提示词
        """
        # 构建已执行步骤历史
        steps_history = ""
        for step in context.steps:
            steps_history += f"\n步骤{step['iteration']}: 调用 {step['tool_name']} 参数={step['arguments']} -> 结果已记录"
        
        # 获取中间变量
        variables_info = ""
        if context.variables:
            variables_info = "\n当前可用变量:\n"
            for key, value in context.variables.items():
                if isinstance(value, str) and len(value) > 50:
                    value = value[:50] + "..."
                variables_info += f"  - {key}: {value}\n"
        
        prompt = f"""请分析以下用户请求，决定下一步操作：

用户请求：
{user_request}

已执行步骤：
{steps_history if steps_history else "暂无"}

{variables_info}

决策规则：
1. 如果任务已经完成（所有工具调用已执行，结果已保存），可以直接给出最终答案
2. 如果需要继续执行，选择合适的工具进行调用
3. 可以将前一个工具的输出作为后一个工具的输入
4. 注意使用上下文变量（如前一步的结果）
5. **必须实际调用工具完成任务，不能凭空回答**

当前任务分析：
- 如果用户要求保存到文件，必须调用 save_to_file 工具
- 如果用户要求访问网页，必须调用 curl 工具
- 如果用户要求搜索文件，必须调用 search_files_by_keyword 工具

输出格式要求：
- 完成任务：{{"done": true, "answer": "最终回答内容"}}
- 继续调用工具：{{"done": false, "tool_call": {{"name": "工具名称", "arguments": {{"参数名": "参数值"}}}}}}

请直接输出JSON格式，不要包含其他内容。
"""
        
        return prompt

    def execute_chained_tool_call(self, user_request: str, max_iterations: int = 10) -> str:
        """
        执行链式工具调用
        
        Args:
            user_request: 用户请求
            max_iterations: 最大迭代次数
            
        Returns:
            最终回答
        """
        # 初始化上下文
        context = ChainedToolContext(max_iterations=max_iterations)
        
        # 初始化消息历史
        messages = []
        
        # 获取系统提示
        system_prompt = None
        for msg in self.conversation:
            if msg["role"] == "system":
                system_prompt = msg["content"]
                break
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": user_request})
        
        # 循环执行
        while context.should_continue():
            # 构建分析提示词
            analysis_prompt = self.build_analysis_prompt(user_request, context)
            
            # 添加到消息历史
            messages.append({"role": "user", "content": analysis_prompt})
            
            # 调用LLM决策
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                
                llm_response = response.choices[0].message.content.strip()
                
                # 解析JSON响应
                try:
                    decision = json.loads(llm_response)
                except json.JSONDecodeError:
                    # 如果不是有效的JSON，尝试提取JSON部分
                    match = re.search(r'\{.*\}', llm_response, re.DOTALL)
                    if match:
                        json_str = match.group(0)
                        # 尝试修复JSON中的换行符问题
                        try:
                            decision = json.loads(json_str)
                        except json.JSONDecodeError:
                            # 尝试转义字符串中的换行符
                            import ast
                            try:
                                # 使用ast.literal_eval作为后备解析方法
                                decision = ast.literal_eval(json_str)
                            except:
                                return f"解析LLM响应失败: {llm_response[:200]}..."
                    else:
                        return f"LLM响应不是有效的JSON格式: {llm_response[:200]}..."
                
                # 检查是否完成
                if decision.get("done"):
                    final_answer = decision.get("answer", "")
                    context.complete(final_answer)
                    return final_answer
                
                # 继续调用工具
                tool_call = decision.get("tool_call")
                if tool_call:
                    tool_name = tool_call.get("name")
                    arguments = tool_call.get("arguments", {})
                    
                    print(f"[DEBUG] 准备调用工具: {tool_name}, 参数: {arguments}")
                    
                    # 执行工具
                    result = self._execute_tool(tool_name, arguments)
                    
                    print(f"[DEBUG] 工具调用结果: {result[:100]}...")
                    
                    # 记录步骤
                    context.add_step(tool_name, arguments, result)
                    context.increment_iteration()
                    
                    # 解析结果并提取有用信息作为变量
                    try:
                        result_data = json.loads(result)
                        if result_data.get("status") == "success":
                            # 提取有用信息
                            if "files" in result_data:
                                context.set_variable("found_files", result_data["files"])
                            if "content" in result_data:
                                context.set_variable("last_content", result_data["content"])
                            if "data" in result_data:
                                context.set_variable("last_data", result_data["data"])
                    except:
                        pass
                    
                    # 添加工具结果到消息历史
                    messages.append({
                        "role": "assistant",
                        "content": f"工具调用结果:\n{result[:500]}..." if len(result) > 500 else result
                    })
                
                else:
                    return "LLM未返回有效的工具调用"
                    
            except Exception as e:
                return f"链式调用执行失败: {str(e)}"
        
        return f"达到最大迭代次数({max_iterations})，任务未完成。当前步骤:\n{context.get_summary()}"

    def _execute_tool(self, tool_name: str, arguments: dict) -> str:
        """
        执行工具调用
        
        Args:
            tool_name: 工具名称
            arguments: 调用参数
            
        Returns:
            工具执行结果
        """
        if tool_name == "anythingllm_query":
            return self.anythingllm_query(arguments.get("message", ""))
        elif tool_name == "list_available_skills":
            return list_available_skills()
        elif tool_name == "load_skill_content":
            return load_skill_content(arguments.get("skill_name", ""))
        elif tool_name == "search_files_by_keyword":
            return search_files_by_keyword(
                arguments.get("directory", ""),
                arguments.get("keyword", "")
            )
        elif tool_name == "summarize_file_content":
            return summarize_file_content(arguments.get("filepath", ""))
        elif tool_name == "save_to_file":
            return save_to_file(
                arguments.get("content", ""),
                arguments.get("filepath", "")
            )
        elif tool_name == "curl":
            return self.curl(arguments.get("url", ""))
        else:
            return json.dumps({
                "status": "error",
                "message": f"未知工具: {tool_name}"
            }, ensure_ascii=False)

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
                    result = self._execute_tool(tool_name, json.loads(tool_call.function.arguments))
                    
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
                        "content": result,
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
            result = self._execute_tool(tool_name, json.loads(tool_call.function.arguments))
            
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
                "content": result,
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
                    result = self._execute_tool(tool_name, json.loads(tool_call.function.arguments))
                    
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
                        "content": result,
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
