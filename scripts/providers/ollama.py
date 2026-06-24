#!/usr/bin/env python3
"""
Ollama Provider - 本地视觉模型
"""

import requests
import base64
from typing import Dict, Any
import logging

logger = logging.getLogger('vision.ollama')

class OllamaProvider:
    """Ollama本地视觉模型Provider"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化Ollama Provider

        Args:
            config: Provider配置
        """
        self.base_url = config.get('base_url', 'http://localhost:11434')
        self.model = config.get('model', 'qwen2.5vl:3b')
        self.timeout = config.get('timeout', 30)

    def describe_image(self, image_data: bytes, prompt: str = "请详细描述这张图片的内容") -> str:
        """
        调用Ollama视觉模型描述图片

        Args:
            image_data: 图片二进制数据
            prompt: 提示词

        Returns:
            图片描述文字
        """
        # 编码图片为base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')

        # 构建请求
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "images": [image_base64],
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 2048
            }
        }

        logger.info(f"Calling Ollama API: {self.model}")

        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()

            result = response.json()
            description = result.get('response', '')

            if not description:
                raise ValueError("Empty response from Ollama")

            logger.info(f"Ollama response length: {len(description)} chars")
            return description

        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama API error: {e}")
            raise RuntimeError(f"Ollama API error: {e}")

    def is_available(self) -> bool:
        """
        检查Ollama是否可用

        Returns:
            是否可用
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                # 检查是否有视觉模型
                vision_models = [m for m in models if 'vision' in m['name'].lower() or 'vl' in m['name'].lower()]
                return len(vision_models) > 0
            return False
        except Exception:
            return False

    def list_models(self) -> list:
        """
        列出可用的视觉模型

        Returns:
            模型列表
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                # 过滤视觉模型
                vision_keywords = ['vision', 'vl', 'llava', 'bakllava', 'moondream']
                vision_models = [
                    m['name'] for m in models
                    if any(keyword in m['name'].lower() for keyword in vision_keywords)
                ]
                return vision_models
            return []
        except Exception:
            return []
