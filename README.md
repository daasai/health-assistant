# 🦞健康助理

一个基于智能穿戴设备 + NotebookLM 的个人健康顾问，为你提供每日健康洞察和个性化建议。

## ✨ 特性

- **数据驱动**：基于真实穿戴设备数据，不是空泛建议
- **个性化**：根据你的健康关切定制建议
- **专业可信**：基于文献的医学级建议（由NotebookLM提供）
- **零使用门槛**：配置简单，每日自动推送

## 🎯 MVP功能

- ✅ 支持Garmin穿戴设备
- ✅ 首次对话收集健康关切
- ✅ 每日定时健康报告
- ✅ NotebookLM AI建议生成
- ✅ 飞书消息推送
- ✅ 历史数据存储（30天）

## 📋 前置条件

1. **OpenClaw**：已安装并配置至少一个IM平台（飞书/微信/Telegram/Discord）
2. **NotebookLM CLI**：已安装并完成Google授权
   ```bash
   pipx install notebooklm-py
   notebooklm login
   ```
3. **智能穿戴设备**：目前支持Garmin设备

## 🚀 快速开始

### 1. 安装 (通过 ClawHub)

在 OpenClaw 终端中执行一键安装：

```bash
clawhub-install <your-github-username>/health-assistant
```
（这将会自动拉取代码并配置好依赖环境）


### 2. 配置穿戴设备

对于Garmin设备：

```bash
# 运行Garmin授权
python scripts/setup_garmin.py
```

按照提示：
1. 打开浏览器访问提示的URL
2. 登录Garmin账号
3. 授权完成后，凭证会保存到本地

### 3. 配置 OpenClaw

*(在使用 `clawhub-install` 安装后，此步骤已自动完成)*

### 4. 首次使用

通过你的 IM 平台（如飞书）向 OpenClaw 发送消息：

```text
生成健康报告
```
或者输入任意文字，如果是初次使用，技能会自动拦截并开启配置对话引导：

```
🦞健康助理: 你好！我是你的个人健康顾问。为了给你提供个性化的建议，我想了解一下你的健康关切。

你目前最关心的健康问题是？（可以多选）
A. 改善睡眠
B. 减肥/控制体重
C. 缓解压力
D. 提升精力
E. 改善已知的健康问题（如：高血压、尿酸高、关节痛等）
F. 其他：__________
```

### 5. 配置定时报告

编辑OpenClaw的定时任务（cron或heartbeat）：

```yaml
# 示例：每天早上8:30推送报告
name: "每日健康报告"
schedule: "30 8 * * *"
command: "/path/to/health-assistant/venv/bin/python /path/to/health-assistant/src/main.py --daily-report"
```

## 📁 项目结构

```
health-assistant/
├── README.md              # 本文件
├── requirements.txt       # Python依赖
├── SKILL.md              # OpenClaw技能配置
├── src/
│   ├── main.py           # 主入口
│   ├── config.py          # 配置管理
│   ├── garmin_client.py   # Garmin数据获取
│   ├── report_generator.py # 报告生成
│   └── prompts/           # 提示词模板
│       ├── base.py
│       ├── sleep_quality.py
│       ├── stress_management.py
│       └── ...
└── data/
    └── history.json      # 历史数据（自动生成）
```

## 📊 使用示例

### 每日报告示例

```
📊 每日健康报告 | 2026-02-28

💤 睡眠
• 总时长: 7.2 小时
• 深睡: 1.8 小时 (25%)
• 浅睡: 4.1 小时
• REM: 1.3 小时
• 评分: 82/100

👟 运动数据
• 总步数: 8540 步
• 距离: 6.5 km
• 目标完成: 148.5%

❤️ 身体状态
• 昨晚平均HRV: 38
• 周平均HRV: 36
• 状态: RECOVERING

🔋 身体电量
• 当前电量: 72
• 最大电量: 85

💡 今日建议
### AI生成的个性化建议...

---
由 🦞健康助理 自动生成
```

### 主动查询

```
用户: 我最近一周睡得怎么样？

🦞健康助理: 让我查看你最近7天的睡眠数据...

[分析报告和趋势图]
```

## 🔒 隐私与安全

- **数据本地化**：所有健康数据存储在本地，不上`传到云端
- **凭证加密**：穿戴设备API凭证加密存储
- **输出脱敏**：AI建议中不包含具体诊断和指标数值
- **用户控制**：可随时删除配置和历史数据

## 🛠️ 故障排查

### 问题：无法连接Garmin

**解决方案：**
```bash
# 重新授权
python scripts/setup_garmin.py --reset
```

### 问题：NotebookLM查询失败

**解决方案：**
```bash
# 检查NotebookLM是否已登录
notebooklm list

# 如果未登录，重新授权
notebooklm login
```

### 问题：报告未按时推送

**解决方案：**
- 检查OpenClaw定时任务配置
- 查看OpenClaw日志确认任务执行情况

## 📝 更新日志

### v0.1.0 (2026-02-28)
- ✅ MVP版本发布
- ✅ 支持Garmin设备
- ✅ 飞书消息推送
- ✅ 每日健康报告
- ✅ 个性化健康关切配置

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [OpenClaw](https://github.com/openclaw/openclaw) - AI助理框架
- [garth](https://github.com/matin/garth) - Garmin API客户端
- [notebooklm-py](https://github.com/teng-lin/notebooklm-py) - NotebookLM CLI工具

---

**Made with ❤️ by Susan**
