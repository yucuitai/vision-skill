#!/usr/bin/env python3
"""
Vision Skill - 图片识别工具
为无视觉能力的模型（如DeepSeek）添加图片理解能力
"""

import sys
import os
import json
import hashlib
import base64
import argparse
from pathlib import Path
from typing import Optional, Dict, Any
import logging

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from config import load_config, get_provider_config
from providers.ollama import OllamaProvider
from providers.qwen import QwenProvider

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('vision')

class VisionProcessor:
    """视觉处理器主类"""

    def __init__(self, config_path: Optional[str] = None):
        """初始化视觉处理器"""
        self.config = load_config(config_path)
        self.providers = {}
        self.cache_dir = Path(self.config.get('cache', {}).get('directory', '~/.cache/vision-skill')).expanduser()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._init_providers()

    def _init_providers(self):
        """初始化所有启用的Provider"""
        providers_config = self.config.get('providers', {})

        # 初始化Ollama
        if providers_config.get('ollama', {}).get('enabled', False):
            try:
                self.providers['ollama'] = OllamaProvider(providers_config['ollama'])
                logger.info("Ollama provider initialized")
            except Exception as e:
                logger.warning(f"Failed to init Ollama: {e}")

        # 初始化通义千问
        if providers_config.get('qwen', {}).get('enabled', False):
            try:
                self.providers['qwen'] = QwenProvider(providers_config['qwen'])
                logger.info("Qwen provider initialized")
            except Exception as e:
                logger.warning(f"Failed to init Qwen: {e}")

    def _get_image_hash(self, image_data: bytes) -> str:
        """计算图片的SHA256哈希"""
        return hashlib.sha256(image_data).hexdigest()

    def _load_image(self, image_path: str) -> bytes:
        """加载图片文件"""
        path = Path(image_path).expanduser()
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        # 检查文件大小
        max_size = self.config.get('image', {}).get('max_size', 10 * 1024 * 1024)
        if path.stat().st_size > max_size:
            raise ValueError(f"Image too large: {path.stat().st_size} > {max_size}")

        return path.read_bytes()

    def _encode_image(self, image_data: bytes) -> str:
        """将图片编码为base64"""
        return base64.b64encode(image_data).decode('utf-8')

    def process_image(self, image_path: str, prompt: str = "请详细描述这张图片的内容") -> str:
        """
        处理图片并返回描述

        Args:
            image_path: 图片文件路径
            prompt: 提示词

        Returns:
            图片的文字描述
        """
        # 加载图片
        image_data = self._load_image(image_path)
        image_hash = self._get_image_hash(image_data)

        # 检查缓存
        if self.config.get('cache', {}).get('enabled', True):
            cache_file = self.cache_dir / f"{image_hash}.json"
            if cache_file.exists():
                try:
                    cache_data = json.loads(cache_file.read_text())
                    logger.info(f"Cache hit for {image_hash[:8]}...")
                    return cache_data['description']
                except Exception:
                    pass

        # 尝试各个Provider
        default_provider = self.config.get('default_provider', 'ollama')
        provider_order = [default_provider] + [p for p in self.providers.keys() if p != default_provider]

        last_error = None
        for provider_name in provider_order:
            if provider_name not in self.providers:
                continue

            provider = self.providers[provider_name]
            try:
                logger.info(f"Trying provider: {provider_name}")
                description = provider.describe_image(image_data, prompt)

                # 保存到缓存
                if self.config.get('cache', {}).get('enabled', True):
                    cache_file = self.cache_dir / f"{image_hash}.json"
                    cache_data = {
                        'hash': image_hash,
                        'provider': provider_name,
                        'description': description,
                        'prompt': prompt
                    }
                    cache_file.write_text(json.dumps(cache_data, ensure_ascii=False, indent=2))

                return description
            except Exception as e:
                logger.warning(f"Provider {provider_name} failed: {e}")
                last_error = e
                continue

        raise RuntimeError(f"All providers failed. Last error: {last_error}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Vision Skill - 图片识别工具')
    parser.add_argument('image', help='图片文件路径')
    parser.add_argument('prompt', nargs='?', default='请详细描述这张图片的内容', help='提示词')
    parser.add_argument('--config', '-c', help='配置文件路径')
    parser.add_argument('--provider', '-p', help='指定Provider')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--json', '-j', action='store_true', help='JSON格式输出')

    args = parser.parse_args()

    try:
        processor = VisionProcessor(args.config)
        description = processor.process_image(args.image, args.prompt)

        if args.json:
            result = {
                'success': True,
                'image': args.image,
                'prompt': args.prompt,
                'description': description
            }
            output = json.dumps(result, ensure_ascii=False, indent=2)
        else:
            output = description

        if args.output:
            Path(args.output).write_text(output, encoding='utf-8')
            print(f"Result saved to: {args.output}")
        else:
            print(output)

    except Exception as e:
        if args.json:
            result = {
                'success': False,
                'error': str(e)
            }
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
