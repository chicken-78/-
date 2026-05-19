# AI聊天机器人 (practice05)

基于LM Studio的本地AI聊天机器人，具有智能对话压缩、AnythingLLM查询和技能系统功能。

## 功能特点

1. **智能对话压缩**：当对话历史超过5轮或上下文长度超过3000字符时，自动触发LLM执行聊天记录总结
2. **压缩策略**：保留最近30%的对话原文，压缩前面70%的内容
3. **多模型支持**：支持qwen和glm模型切换
4. **网络访问**：集成curl命令，可直接访问网页并返回内容
5. **AnythingLLM查询**：通过API接口查询AnythingLLM文档仓库中的内容
6. **技能系统**：支持动态加载技能，根据用户需求自动调用相应技能
7. **命令行和Web界面**：提供两种交互方式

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

### 技能系统

技能系统允许动态加载和管理各种技能，每个技能存储在`skills`目录下的`.md`文件中，包含YAML front matter和正文内容。

#### 技能文件格式

技能文件采用Markdown格式，包含两部分：
1. **YAML front matter**：在`---`标记之间，包含`name`和`description`字段
2. **正文内容**：YAML front matter之后的部分，包含技能规则和使用说明

示例：
```markdown
---
name: skill_name
description: 技能描述
---

# 技能标题

## 技能规则
1. 规则1
2. 规则2
...
```

#### 可用技能

1. **notice（通知撰写技能）**
   - 描述：当用户要求撰写通知、修改通知、润色通知时使用此技能
   - 规则：
     - 通知标题不能以"通知"二字开头
     - 必须冠以"XX部"的前缀
     - 如果用户告知了部门，使用该部门名称；否则使用"XX部"

#### 技能调用流程

当用户需要使用技能时，系统会自动：
1. 调用`list_available_skills`获取所有可用技能
2. 根据用户需求判断需要使用哪个技能
3. 调用`load_skill_content`加载该技能的完整内容
4. 按照技能规则执行任务

## 快速开始

### 环境要求

- Python 3.6+
- openai库
- LM Studio（本地运行的模型服务）
- AnythingLLM（本地运行的文档管理服务，可选）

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
# 测试技能功能
python test_skills.py

# 测试对话压缩功能
python test_compress.py

# 测试AnythingLLM查询功能
python test_anythingllm_simple.py
```

### 技能测试示例

#### 测试1：撰写通知（不告知部门）

用户输入：
```
撰写关于五一节放假的通知
```

预期输出：
- 系统自动调用notice技能
- 生成的通知以"XX部通知"开头

#### 测试2：撰写通知（告知部门）

用户输入：
```
我是销售部，撰写关于五一节放假的通知
```

预期输出：
- 系统自动调用notice技能
- 生成的通知以"销售部通知"开头

## 项目结构

```
practice05/
├── chatbot.py          # 核心聊天机器人类
├── main.py             # 命令行和Web界面
├── .env                # 环境变量配置
├── skills/             # 技能目录
│   └── notice.md       # 通知撰写技能
├── test_skills.py     # 技能功能测试
├── test_compress.py   # 对话压缩功能测试
├── test_anythingllm_simple.py  # AnythingLLM查询测试
└── README.md           # 项目说明
```

## 注意事项

- 需要先启动LM Studio并加载模型
- 技能文件存放在`skills`目录下
- 每个技能文件必须包含YAML front matter
- 技能系统会根据用户输入自动判断需要使用的技能
- AnythingLLM查询功能需要在.env文件中配置：
  - ANYTHINGLLM_API_KEY：API密钥
  - ANYTHINGLLM_WORKSPACE_SLUG：工作区slug
