# AI聊天机器人 - Practice06

## 功能概述

本项目实现了**链式工具调用（Chained Tool Calls）**功能，允许AI根据前一个工具的输出作为后一个工具的输入参数，自主决定下一步操作。

## 新增功能

### 1. 链式调用上下文管理器 (ChainedToolContext)
- 记录每一步的调用和结果
- 存储中间变量供后续步骤使用
- 设置最大迭代次数，防止无限循环[README.md](README.md)

### 2. 链式调用执行函数 (execute_chained_tool_call)
- 初始化消息历史，包含system prompt
- 循环执行工具调用（最多max_iterations次）
- 解析LLM响应（支持JSON格式）
- 根据中间结果自主决定下一步操作

### 3. 分析提示词构建函数 (build_analysis_prompt)
- 包含用户原始请求
- 包含已执行的工具调用历史
- 包含决策规则说明
- 包含JSON输出格式要求

### 4. 新增工具
- `search_files_by_keyword` - 搜索目录下包含关键词的文件
- `summarize_file_content` - 总结文件内容
- `save_to_file` - 将内容保存到文件

## 输出格式要求

LLM需要按照以下JSON格式返回决策：

### 完成任务时：
```json
{"done": true, "answer": "最终回答内容"}
```

### 继续调用工具时：
```json
{"done": false, "tool_call": {"name": "工具名称", "arguments": {"参数名": "参数值"}}}
```

## 测试用例

### 测试1: 文件搜索链式调用
```
用户请求：查找 practice05 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容

预期流程：
1. 调用 search_files_by_keyword("../practice05", "def")
2. 获取文件列表
3. 对每个文件调用 summarize_file_content
4. 根据总结结果给出最终回答
```

### 测试2: 技能查询链式调用
```
用户请求：我想了解notice技能的详细规则

预期流程：
1. 调用 list_available_skills()
2. 获取技能列表，发现notice技能
3. 调用 load_skill_content("notice")
4. 返回notice技能的完整规则
```

### 测试3: 网页处理链式调用
```
用户请求：访问 http://example.com 并提取页面标题，保存到title.txt

预期流程：
1. 调用 curl("http://example.com")
2. 获取网页内容
3. 提取页面标题
4. 调用 save_to_file(标题内容, "title.txt")
5. 返回保存结果
```

## 使用方法

### 命令行界面
```bash
python main.py
```

### 可用命令
```
/help 或 /h     - 显示帮助
/models 或 /m  - 显示可用模型
/switch [模型] - 切换模型
/params        - 查看当前参数
/set [参数]    - 设置参数
/save          - 保存对话
/load          - 加载对话
/clear 或 /c   - 清空对话历史
/stats 或 /s   - 查看统计
/compress      - 手动压缩对话历史
/status        - 查看对话状态
/curl [URL]    - 使用curl访问网页
/anythingllm [查询] - 查询AnythingLLM文档仓库
/chain [请求]  - 使用链式工具调用执行复杂任务
/quit 或 /q    - 退出
/web           - 启动Web界面
```

### 链式调用示例
```bash
# 示例1: 文件处理
/chain 查找 practice05 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容

# 示例2: 技能查询
/chain 我想了解notice技能的详细规则

# 示例3: 网页处理
/chain 访问 http://example.com 并提取页面标题，保存到title.txt
```

### 启动Web界面
```bash
python main.py --web
```

## 项目结构

```
practice06/
├── chatbot.py          # 核心聊天机器人类
├── main.py             # 主程序入口
├── .env                # 环境变量配置
├── skills/             # 技能文件目录
│   └── notice.md       # notice技能定义
├── test_chained.py     # 链式调用测试脚本
└── README.md           # 项目说明文档
```

## 依赖要求

- Python 3.6+
- openai
- gradio (用于Web界面)

## 注意事项

1. 需要先启动LM Studio并加载模型
2. 需要配置.env文件中的API参数
3. 链式调用功能通过 `/chain` 命令触发
4. 最大迭代次数默认为10次，防止无限循环
