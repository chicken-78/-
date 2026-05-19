# Main.py - 聊天机器人系统核心实现

## 📁 文件位置
- **路径**: ./main.py
- **大小**: 14725 字节

## 🎯 主要功能

### CLI 交互 (命令行模式)
| 函数 | 说明 |
|------|------|
| run_cli | 运行命令行界面 |
| clear_chat | 清除聊天记录 |
| respond | 生成响应内容 |

### Web 集成 (网页模式)
| 函数 | 说明 |
|------|------|
| run_web | 运行网页端 |
| chat_with_bot | 与 Bot 进行对话 |
| save_conversation | 保存对话记录 |
| load_conversation | 加载对话记录 |
| compress_conversation | 压缩对话数据 |

### 系统管理
| 函数 | 说明 |
|------|------|
| update_status | 更新状态信息 |
| update_model | 更新模型配置 |

## 📊 总结
这是一个完整的聊天机器人系统核心实现，支持：
- ✅ 命令行多轮对话
- ✅ 网页端集成访问  
- ✅ Bot 对话功能
- ✅ 对话记录的全生命周期管理（保存/加载/压缩）
- ✅ 动态状态和模型配置更新

## 📝 已保存的分析报告
1. main_summary.txt - 基础分析摘要
2. main.py_analysis.txt - 详细分析报告

如需运行此程序，使用：`python main.py`