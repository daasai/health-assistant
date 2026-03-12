"""
报告生成模块
负责组装 Prompt 并调用 NotebookLM 生成健康建议
"""

import subprocess
import json
from typing import Dict, List, Optional
from datetime import datetime
from src.prompts.base import format_base_prompt, PRIVACY_RULES
from src.config import UserConfig

class ReportGenerator:
    """健康报告生成器"""
    
    def __init__(self, user_config: UserConfig):
        self.user_config = user_config

    def _format_concerns(self) -> str:
        """格式化健康关切"""
        concerns = self.user_config.health_concerns
        conditions = [c['condition'] for c in self.user_config.specific_conditions]
        all_concerns = list(set(concerns + conditions))
        return "\n".join([f"- {c}" for c in all_concerns])

    def _format_history(self, history: List[Dict]) -> str:
        """格式化历史数据（简略版）"""
        if not history:
            return "暂无历史数据"
        
        lines = []
        for record in history[-7:]:  # 最近7天
            date = record.get('date', 'Unknown')
            sleep_score = record.get('sleep', {}).get('score', 'N/A')
            steps = record.get('steps', {}).get('total_steps', 'N/A')
            lines.append(f"- {date}: 睡眠评分 {sleep_score}, 步数 {steps}")
        return "\n".join(lines)

    def generate_prompt(self, daily_data: Dict, history: List[Dict]) -> str:
        """生成完整的 AI Prompt"""
        
        # 提取各项数据，处理缺失值
        sleep = daily_data.get('sleep') or {}
        steps = daily_data.get('steps') or {}
        hrv = daily_data.get('hrv') or {}
        bb = daily_data.get('body_battery') or {}
        stress = daily_data.get('stress') or {}
        intensity = daily_data.get('intensity') or {}

        # 这里的模块化逻辑可以根据 PRD 进一步扩展，目前先用基础模板
        analysis_modules = """
### 1. 数据洞察
分析睡眠、HRV和压力之间的关联，指出表现异常或出色的指标。

### 2. 今日针对性建议
基于用户的健康关切（睡眠、压力、尿酸等），给出3-4个极其具体的行动建议。

### 3. 给你的小贴士
分享一个基于功能医学的小知识点。
"""

        prompt = format_base_prompt(
            USER_CONCERNS=self._format_concerns(),
            HISTORY_DATA=self._format_history(history),
            DATE=daily_data.get('date', datetime.now().strftime('%Y-%m-%d')),
            SLEEP_TOTAL_HOURS=sleep.get('total_hours', 'N/A'),
            SLEEP_DEEP_HOURS=sleep.get('deep_hours', 'N/A'),
            SLEEP_DEEP_PERCENT=sleep.get('deep_percent', 'N/A'),
            SLEEP_LIGHT_HOURS=sleep.get('light_hours', 'N/A'),
            SLEEP_REM_HOURS=sleep.get('rem_hours', 'N/A'),
            SLEEP_SCORE=sleep.get('score', 'N/A'),
            STEPS_TOTAL=steps.get('total_steps', 'N/A'),
            STEPS_DISTANCE=steps.get('distance_km', 'N/A'),
            STEPS_COMPLETION=steps.get('completion_percent', 'N/A'),
            HRV_LAST_NIGHT=hrv.get('last_night_avg', 'N/A'),
            HRV_WEEKLY=hrv.get('weekly_avg', 'N/A'),
            HRV_STATUS=hrv.get('status', 'N/A'),
            BODY_BATTERY_CURRENT=bb.get('current', 'N/A'),
            BODY_BATTERY_MAX=bb.get('max', 'N/A'),
            STRESS_OVERALL=stress.get('overall', 'N/A'),
            STRESS_LOW=stress.get('low_duration', 'N/A'),
            STRESS_MEDIUM=stress.get('medium_duration', 'N/A'),
            STRESS_HIGH=stress.get('high_duration', 'N/A'),
            STRESS_REST=stress.get('rest_duration', 'N/A'),
            INTENSITY_MODERATE=intensity.get('moderate', 'N/A'),
            INTENSITY_VIGOROUS=intensity.get('vigorous', 'N/A'),
            INTENSITY_GOAL=intensity.get('weekly_goal', 'N/A'),
            ANALYSIS_MODULES=analysis_modules
        )
        
        return prompt

    def call_notebooklm(self, prompt: str) -> Optional[str]:
        """调用 NotebookLM CLI 获取建议"""
        try:
            # 使用 notebooklm-py CLI 工具
            # 注意：实际生产中可能需要更复杂的会话管理
            process = subprocess.Popen(
                ['notebooklm', 'ask', prompt],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(timeout=60)
            
            if process.returncode == 0:
                return stdout.strip()
            else:
                print(f"❌ NotebookLM 调用失败: {stderr}")
                return None
        except Exception as e:
            print(f"❌ 调用 NotebookLM 异常: {e}")
            return None

    def format_final_report(self, daily_data: Dict, ai_suggestion: str) -> str:
        """格式化最终发送的消息报告"""
        date_str = daily_data.get('date', datetime.now().strftime('%Y-%m-%d'))
        sleep = daily_data.get('sleep') or {}
        steps = daily_data.get('steps') or {}
        hrv = daily_data.get('hrv') or {}
        bb = daily_data.get('body_battery') or {}
        
        report = f"""📊 每日健康报告 | {date_str}

💤 睡眠
• 总时长: {sleep.get('total_hours', 'N/A')} 小时
• 深睡: {sleep.get('deep_hours', 'N/A')} 小时 ({sleep.get('deep_percent', 0)}%)
• 评分: {sleep.get('score', 'N/A')}/100

👟 运动数据
• 总步数: {steps.get('total_steps', 'N/A')} 步
• 目标完成: {steps.get('completion_percent', 'N/A')}%

❤️ 身体状态
• 昨晚平均HRV: {hrv.get('last_night_avg', 'N/A')}
• 状态: {hrv.get('status', 'N/A')}

🔋 身体电量
• 当前电量: {bb.get('current', 'N/A')}

💡 今日建议
{ai_suggestion}

---
由 🦞健康健康 自动生成
"""
        return report
