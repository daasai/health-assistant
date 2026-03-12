---
name: "health-assistant"
description: "基于穿戴设备和AI的个性化每日健康顾问"
author: "Susan"
version: "0.1.0"
intents:
  - "生成健康报告"
  - "重置配置"
cron:
  - name: "daily-health-report"
    schedule: "0 8 * * *"
    command: "python src/main.py --daily-report --quiet"
---

# 🦞健康健康 (Health Assistant)

基于智能穿戴设备数据和 NotebookLM 的个性化健康顾问。

## 技能描述
每天自动同步你的穿戴设备数据（目前支持 Garmin），结合你的个人健康关切（如睡眠改善、压力缓解、尿酸管理等），利用 NotebookLM 生成专业的医学级建议。

## 接口定义

### 触发每日报告
**命令**: `python src/main.py --daily-report`
**说明**: 通常由系统定时任务 (Cron/Heartbeat) 触发。

### 交互配置
**意图**: `configure_health_assistant`
**说明**: 引导用户设置健康关切和绑定设备。
**流程**:
1. 欢迎并询问健康关切 (A-F)。
2. 选择设备 (1. Garmin)。
3. 提供账号信息。
4. 确认推送时间。
5. 完成配置及开启每日报告。

## 依赖服务
- **Garmin API**: 需要提供 Garmin 账号授权（本地存储）。
- **NotebookLM CLI**: 需预先安装 `notebooklm-py` 并登录。
- **OpenClaw Message Plugin**: 用于将报告推送到飞书/微信等。
