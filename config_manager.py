"""
配置管理模块
负责 API Key 的存储、读取和验证
"""
import json
import os
import sys
from pathlib import Path


# 内置 API Key（打包后使用）
BUILTIN_API_KEY = "LnZlV29G1cGtTTTnPJDVwLLHbP83j6Hz"


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_file: str = "config.json"):
        # 获取程序运行目录
        if getattr(sys, 'frozen', False):
            # 打包后的 exe，使用 exe 所在目录
            self.app_dir = Path(sys.executable).parent
        else:
            # 开发环境，使用脚本目录
            self.app_dir = Path(__file__).parent

        self.config_file = self.app_dir / config_file
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """加载配置文件"""
        default_config = {
            "api_key": BUILTIN_API_KEY,  # 使用内置 API Key 作为默认值
            "always_on_top": True
        }

        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    default_config.update(config)
            except (json.JSONDecodeError, IOError):
                pass

        return default_config

    def save_config(self) -> bool:
        """保存配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except IOError:
            return False

    @property
    def api_key(self) -> str:
        """获取 API Key"""
        return self.config.get("api_key", BUILTIN_API_KEY)

    @api_key.setter
    def api_key(self, value: str):
        """设置 API Key"""
        self.config["api_key"] = value.strip()
        self.save_config()

    @property
    def always_on_top(self) -> bool:
        """获取窗口置顶设置"""
        return self.config.get("always_on_top", True)

    @always_on_top.setter
    def always_on_top(self, value: bool):
        """设置窗口置顶"""
        self.config["always_on_top"] = value
        self.save_config()

    def is_api_key_configured(self) -> bool:
        """检查是否已配置 API Key"""
        return bool(self.api_key)
