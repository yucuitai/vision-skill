# Vision Skill - 为DeepSeek装上眼睛（自用）

这是一个Claude Code Skill，为没有视觉能力的模型（如DeepSeek）添加图片识别功能。

## 快速开始

### 1. 安装依赖

```bash
pip install requests pyyaml
```

### 2. 配置文件

配置文件已自动创建：`~/.claude/skills/vision-skill/config.yaml`

默认配置：
- **首选**：本地Ollama视觉模型 `qwen2.5vl:3b`（免费）
- **备用**：通义千问 `qwen3.6-flash`（国内快速）

### 3. 测试

```bash
# 使用Ollama本地模型测试
python ~/.claude/skills/vision-skill/scripts/vision.py /path/to/your/image.png

# 指定提示词
python ~/.claude/skills/vision-skill/scripts/vision.py /path/to/your/image.png "这个界面有什么问题？"
```

## 使用方式

### 方式1：手动调用Skill

在Claude Code中输入：
```
/vision [图片路径] [提示词]
```



## 配置说明

当前配置（`~/.claude/skills/vision-skill/config.yaml`）：

```yaml
# 默认使用Ollama
default_provider: ollama

providers:
  ollama:
    enabled: true
    model: qwen2.5vl:3b  # 本地免费模型

  qwen:
    enabled: true  # 已启用备用
    api_key: sk-***  # 已配置
    model: qwen3.6-flash  # 通义千问最新模型
```

## 支持的Provider

| Provider | 模型 | 优点 | 状态 |
|----------|------|------|------|
| Ollama | qwen2.5vl:3b | 免费，本地运行 | ✅ 已配置 |
| 通义千问 | qwen3.6-flash | 国内快，效果好 | ✅ 已配置 |
| OpenAI | gpt-4o | 效果最好 | ❌ 需要API Key |

## 故障排除

### Ollama连接失败

```bash
# 检查Ollama是否运行
ollama list

# 如果没有运行
ollama serve
```

### 通义千问API错误

检查API Key是否正确设置：
```bash
export QWEN_API_KEY=your-api_key_here
```

## 工作原理

```
用户粘贴图片
    ↓
Skill检测到图片
    ↓
调用视觉模型（Ollama/Qwen）
    ↓
返回文字描述
    ↓
DeepSeek基于描述继续对话
```

## 扩展其他Provider

在 `scripts/providers/` 目录下创建新的Provider文件，实现 `describe_image` 方法即可。
