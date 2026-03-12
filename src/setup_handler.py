"""
对话式配置引导处理器
负责管理首次使用的交互式对话逻辑
"""

import re
from typing import Tuple, Optional
from src.config import UserConfig, save_config
from src.env_checker import EnvChecker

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
        elif step == "CHECK_ENV":
            return self._handle_check_env(message)
        elif step == "INSTALL_WAIT":
            return self._handle_install_retry(message)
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
        """初始欢迎语并检查环境"""
        self.config.setup_step = "CHECK_ENV"
        save_config(self.config)
        
        welcome_msg = (
            "你好！我是你的个人健康顾问 🦞 **健康健康**。\n\n"
            "在开始为您提供建议前，我需要先准备一下 AI 引擎 (NotebookLM)。\n"
            "正在为您进行环境检查... 🔍"
        )
        
        # 立即检查
        if EnvChecker.is_notebooklm_installed() and EnvChecker.is_playwright_ready():
            if EnvChecker.is_logged_in():
                return self._handle_check_env("already_ok")
            else:
                return welcome_msg + "\n\n✅ 依赖已安装，但 **尚未登录**。请在终端执行 `notebooklm login` 完成 Google 登录，完成后回复 '已登录'。"
        
        return welcome_msg + "\n\n⚠️ 检测到缺少必要组件，是否允许我为您 **自动安装**？(回复 '是' 开始，或 '否' 手动安装)"

    def _handle_check_env(self, message: str) -> str:
        """处理环境检查及反馈"""
        msg = message.strip()
        
        if msg == "already_ok" or msg == "已登录":
            if EnvChecker.is_logged_in():
                self.config.setup_step = "CONCERNS"
                save_config(self.config)
                return (
                    "🎉 AI 引擎已就绪！\n\n"
                    "现在，我想了解一下你目前最关心的健康问题（可以多选，输入字母即可，如 'AC'）：\n"
                    "A. 改善睡眠\n"
                    "B. 减肥/控制体重\n"
                    "C. 缓解压力\n"
                    "D. 提升精力\n"
                    "E. 改善特定健康问题（如：高血压、尿酸高、关节痛等）\n"
                    "F. 其他（请直接描述）"
                )
            else:
                return "❌ 似乎还没有登录成功。请确保执行了 `notebooklm login` 并在弹出的浏览器中完成了操作。完成后请回复 '已登录'。"

        if msg in ["是", "确认", "yes", "Y"]:
            self.config.setup_step = "INSTALL_WAIT"
            save_config(self.config)
            
            success, error = EnvChecker.run_install()
            if success:
                return (
                    "✅ **自动化组件安装完成！**\n\n"
                    "最后一步（关键）：由于安全限制，需要您手动进行 Google 登录。\n"
                    "👉 请在终端输入：`notebooklm login` \n"
                    "完成后请回复 **'已登录'**。"
                )
            else:
                return f"❌ 自动安装失败：{error}\n\n建议手动在终端执行 `bash install.sh` 尝试修复。"
        
        return "好的。请手动安装 `notebooklm-py` 并运行 `notebooklm login` 后再回复我。"

    def _handle_install_retry(self, message: str) -> str:
        """从安装等待状态恢复"""
        if "已登录" in message:
            return self._handle_check_env("已登录")
        return "请先完成 `notebooklm login` 登录。完成后回复 '已登录'。"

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
