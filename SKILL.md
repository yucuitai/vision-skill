---
name: vision
description: 图片识别 - 当用户消息中包含图片时，自动调用视觉模型将图片转换为文字描述
---

# 视觉识别 Skill

当用户消息中包含图片时，自动调用视觉模型将图片转换为文字描述。

## 触发条件

当用户消息中包含图片时，自动触发此skill。

## 执行步骤

### 1. 检测图片

检查用户消息中是否包含图片。如果包含图片：

### 2. 保存图片到临时文件

```bash
# 创建临时目录
mkdir -p ~/.cache/vision-skill

# 保存图片（从消息中的图片数据）
# 图片会作为消息的一部分传递
```

### 3. 调用vision.py处理图片

```bash
python ~/.claude/skills/vision-skill/scripts/vision.py [图片文件路径] "请详细描述这张图片的内容"
```

### 4. 返回结果

将vision.py的输出作为图片的文字描述返回给用户。

## 手动调用

如果需要手动识别图片：

```bash
# 识别本地图片
python ~/.claude/skills/vision-skill/scripts/vision.py ./screenshot.png

# 指定提示词
python ~/.claude/skills/vision-skill/scripts/vision.py ./screenshot.png "这个界面有什么问题？"
```

## 配置

配置文件位置：`~/.claude/skills/vision-skill/config.yaml`

## Provider优先级

1. **Ollama本地**（默认）- 免费，隐私，无网络依赖
2. **通义千问VL** - 国内访问快，效果好
3. **OpenAI GPT-4o** - 效果最好，需科学上网

## 故障转移

- 自动检测Provider可用性
- Provider失败时自动切换到下一个
