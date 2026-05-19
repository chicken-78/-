# AI聊天机器人 (practice04)

基于LM Studio的本地AI聊天机器人，具有智能对话压缩和AnythingLLM查询功能。

## 功能特点

1. **智能对话压缩**：当对话历史超过5轮或上下文长度超过3000字符时，自动触发LLM执行聊天记录总结
2. **压缩策略**：保留最近30%的对话原文，压缩前面70%的内容
3. **多模型支持**：支持qwen和glm模型切换
4. **网络访问**：集成curl命令，可直接访问网页并返回内容
5. **AnythingLLM查询**：通过API接口查询AnythingLLM文档仓库中的内容
6. **命令行和Web界面**：提供两种交互方式
7. **Function Call**：支持工具调用，当用户提到"文档仓库"、"文件仓库"或"仓库"时自动触发

## 核心功能

### 对话压缩功能

当满足以下条件之一时，会自动触发对话压缩：
- 对话轮数超过5轮
- 上下文长度超过3000字符

压缩过程：
1. 分离系统消息和普通对话
2. 保留最近30%的对话原文
3. 对前面70%的内容生成摘要
4. 将摘要作为系统消息添加到对话历史中
5. 保留最近的对话内容

### 网络访问功能

使用`/curl [URL]`命令可以访问网页并返回内容，例如：
```
/curl https://wttr.in/青城山
```

### AnythingLLM查询功能

使用`/anythingllm [查询内容]`命令可以查询AnythingLLM文档仓库中的内容，例如：
```
/anythingllm 如何使用Python进行数据分析
```

当用户在聊天中提到"文档仓库"、"文件仓库"或"仓库"时，系统会自动触发AnythingLLM查询。

## 快速开始

### 环境要求

- Python 3.6+
- openai库
- LM Studio（本地运行的模型服务）
- AnythingLLM（本地运行的文档管理服务）

### 运行方式

#### 命令行界面

```bash
python main.py
```

#### Web界面

```bash
python main.py --web
```

### 可用命令

- `/help` 或 `/h` - 显示帮助
- `/models` 或 `/m` - 显示可用模型
- `/switch [模型]` - 切换模型 (qwen/glm)
- `/params` - 查看当前参数
- `/set [参数]` - 设置参数
- `/save` - 保存对话
- `/load` - 加载对话
- `/clear` 或 `/c` - 清空对话历史
- `/stats` 或 `/s` - 查看统计
- `/compress` - 手动压缩对话历史
- `/status` - 查看对话状态（轮数/长度）
- `/curl [URL]` - 使用curl访问网页并返回内容
- `/anythingllm [查询]` - 查询AnythingLLM文档仓库
- `/quit` 或 `/q` - 退出
- `/web` - 启动Web界面

## 测试

运行测试脚本验证功能：

```bash
# 测试对话压缩功能
python test_compress.py

# 测试AnythingLLM查询功能
python test_anythingllm.py
```

## 项目结构

- `chatbot.py` - 核心聊天机器人类，实现对话管理、压缩、网络访问和AnythingLLM查询功能
- `main.py` - 命令行和Web界面
- `test_compress.py` - 对话压缩功能测试
- `test_anythingllm.py` - AnythingLLM查询功能测试

## 注意事项

- 需要先启动LM Studio并加载模型
- 需要先启动AnythingLLM服务（http://localhost:3001）
- 压缩功能依赖于LLM的总结能力
- 网络访问功能需要系统安装curl命令
- AnythingLLM查询功能需要在.env文件中配置：
  - ANYTHINGLLM_API_KEY：API密钥
  - ANYTHINGLLM_WORKSPACE_SLUG：工作区slug
- 测试命令：
  ```bash
  python test_anythingllm_simple.py
  ```
