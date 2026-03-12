"""
对话式配置引导处理器
负责管理首次使用的交互式对话逻辑
"""

import re
from typing import Tuple, Optional
from src.config import UserConfig, save_config

class SetupHandler:
    """处理首次使用的配置对话状态机"""

    def __init__(self, config: UserConfig):
        self.config = config

    def handle_message(self, message: str) -> str:
        """
        处理用户消息并返回回复内容
        
        Args:
            message: 用户输入的文本
            
        Returns:
            回复给用户的文本
        """
        step = self.config.setup_step
        
        if step == "START":
            return self._handle_start()
        elif step == "CONCERNS":
            return self._handle_concerns(message)
        elif step == "DEVICE":
            return self._handle_device(message)
        elif step == "AUTH":
            return self._handle_auth(message)
        elif step == "TIME":
            return self._handle_time(message)
        else:
            return "配置已完成！你可以发送 '生成报告' 来获取今日健康建议。"

    def _handle_start(self) -> str:
        """初始欢迎语并询问关切"""
        self.config.setup_step = "CONCERNS"
        save_config(self.config)
        return (
            "你好！我是你的个人健康顾问 🦞 **健康健康**。\n\n"
            "为了给你提供个性化的建议，我想了解一下你目前最关心的健康问题（可以多选，输入字母即可，如 'AC'）：\n"
            "A. 改善睡眠\n"
            "B. 减肥/控制体重\n"
            "C. 缓解压力\n"
            "D. 提升精力\n"
            "E. 改善特定健康问题（如：高血压、尿酸高、关节痛等）\n"
            "F. 其他（请直接描述）"
        )

    def _handle_concerns(self, message: str) -> str:
        """处理用户对健康关切的回应"""
        mapping = {
            'A': '改善睡眠',
            'B': '减肥/控制体重',
            'C': '缓解压力',
            'D': '提升精力',
            'E': '特定健康问题'
        }
        
        selected = []
        msg_upper = message.upper()
        for key, value in mapping.items():
            if key in msg_upper:
                selected.append(value)
        
        # 如果没有字母匹配，且长度大于1，尝试当作自定义描述
        if not selected:
            if 'F' in msg_upper or len(message) > 2:
                selected.append(message.replace('F', '').replace('f', '').strip())
        
        if not selected:
            return "抱歉，我没太明白。请选择选项（A-F），或者直接告诉我你的健康关注点。"

        # 更新配置
        self.config.health_concerns = list(set(self.config.health_concerns + selected))
        self.config.setup_step = "DEVICE"
        save_config(self.config)
        
        concerns_text = ", ".join(selected) if selected else "您的描述"
        return (
            f"收到！我会重点关注：**{concerns_text}**。\n\n"
            "接下来需要配置你的穿戴设备，我目前支持：\n"
            "1. **Garmin (佳明)**\n"
            "2. Apple Watch (开发中)\n"
            "3. Fitbit (开发中)\n\n"
            "请输入数字或名称选择你的设备。"
        )

    def _handle_device(self, message: str) -> str:
        """处理设备选择"""
        if "1" in message or "garmin" in message.lower() or "佳明" in message:
            self.config.device_config = {"type": "garmin", "domain": "garmin.cn"}
            self.config.setup_step = "AUTH"
            save_config(self.config)
            return (
                "佳明设备配置需要授权。请提供你的 **Garmin 账号 (邮箱)**，"
                "以便我协助你完成同步配置。\n\n"
                "(你的凭证将加密保存在本地)"
            )
        else:
            return "目前仅支持 Garmin（请输入 '1'）。如果你使用其他设备，请留意后续更新。"

    def _handle_auth(self, message: str) -> str:
        """处理授权信息（简化流程）"""
        if "@" in message:
            self.config.device_config["email"] = message.strip()
            self.config.setup_step = "TIME"
            save_config(self.config)
            return (
                f"账号 **{message.strip()}** 已记录。\n\n"
                "最后，请设置每日报告的推送时间。默认为 **08:00**。\n"
                "如果需要修改，请直接回复时间（如 '08:30'），否则回复 '确认'。"
            )
        return "请输入有效的邮箱地址。"

    def _handle_time(self, message: str) -> str:
        """确认推送时间并完成配置"""
        if ":" in message or re.search(r'\d+', message):
            self.config.preferences["report_time"] = message.strip()
        
        self.config.setup_step = "COMPLETED"
        self.config.is_configured = True
        save_config(self.config)
        
        return (
            "✅ **配置完成！**\n\n"
            "从明天起，我将每天按时为你推送健康报告。\n"
            "你也可以随时对我说 '生成报告' 来立即查看最新分析。"
        )
