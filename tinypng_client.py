"""
TinyPNG API 客户端
负责与 TinyPNG API 的交互
"""
import tinify
from pathlib import Path
from typing import Tuple, Optional
from dataclasses import dataclass


@dataclass
class CompressionResult:
    """压缩结果"""
    success: bool
    input_size: int
    output_size: int
    saved_bytes: int
    saved_percentage: float
    error_message: Optional[str] = None
    quota_count: int = 0


class TinyPNGClient:
    """TinyPNG API 客户端"""

    # 支持的图片格式
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.webp'}

    def __init__(self, api_key: str):
        """
        初始化客户端

        Args:
            api_key: TinyPNG API Key
        """
        self.api_key = api_key
        tinify.key = api_key

    @classmethod
    def is_supported_file(cls, file_path: Path) -> bool:
        """
        检查文件是否为支持的图片格式

        Args:
            file_path: 文件路径

        Returns:
            是否支持该格式
        """
        return file_path.suffix.lower() in cls.SUPPORTED_FORMATS

    def validate_api_key(self) -> Tuple[bool, Optional[str]]:
        """
        验证 API Key 是否有效

        Returns:
            (是否有效, 错误信息)
        """
        try:
            # 尝试调用 API 来验证 Key
            tinify.validate()
            return True, None
        except tinify.Error as e:
            if e.status == 403:
                return False, "API Key 无效，请检查后重试"
            elif e.status == 429:
                return False, "本月额度已用完"
            else:
                return False, f"验证失败: {str(e)}"
        except Exception as e:
            return False, f"网络错误: {str(e)}"

    def get_compression_count(self) -> int:
        """
        获取本月已使用的压缩次数

        Returns:
            已使用次数
        """
        try:
            return tinify.compression_count
        except Exception:
            return 0

    def get_quota_info(self) -> Tuple[int, int]:
        """
        获取 API 额度信息

        Returns:
            (已使用次数, 总额度)
        """
        try:
            used = tinify.compression_count
            # TinyPNG 免费账户每月 500 次
            total = 500
            return used, total
        except Exception:
            return 0, 500

    def compress_file(self, input_path: Path, output_path: Path) -> CompressionResult:
        """
        压缩单个文件

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径

        Returns:
            压缩结果
        """
        try:
            # 获取原始文件大小
            input_size = input_path.stat().st_size

            # 调用 TinyPNG API 压缩
            source = tinify.from_file(str(input_path))
            source.to_file(str(output_path))

            # 获取压缩后文件大小
            output_size = output_path.stat().st_size

            # 计算节省的空间
            saved_bytes = input_size - output_size
            saved_percentage = (saved_bytes / input_size * 100) if input_size > 0 else 0

            # 获取使用次数
            quota_count = self.get_compression_count()

            return CompressionResult(
                success=True,
                input_size=input_size,
                output_size=output_size,
                saved_bytes=saved_bytes,
                saved_percentage=saved_percentage,
                quota_count=quota_count
            )

        except tinify.AccountError as e:
            return CompressionResult(
                success=False,
                input_size=0,
                output_size=0,
                saved_bytes=0,
                saved_percentage=0,
                error_message=f"API Key 验证失败: {str(e)}"
            )

        except tinify.ClientError as e:
            return CompressionResult(
                success=False,
                input_size=0,
                output_size=0,
                saved_bytes=0,
                saved_percentage=0,
                error_message=f"客户端错误: {str(e)}"
            )

        except tinify.ServerError as e:
            return CompressionResult(
                success=False,
                input_size=0,
                output_size=0,
                saved_bytes=0,
                saved_percentage=0,
                error_message=f"TinyPNG 服务暂时不可用: {str(e)}"
            )

        except tinify.ConnectionError as e:
            return CompressionResult(
                success=False,
                input_size=0,
                output_size=0,
                saved_bytes=0,
                saved_percentage=0,
                error_message=f"网络连接失败: {str(e)}"
            )

        except Exception as e:
            return CompressionResult(
                success=False,
                input_size=0,
                output_size=0,
                saved_bytes=0,
                saved_percentage=0,
                error_message=f"未知错误: {str(e)}"
            )
