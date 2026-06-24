#!/usr/bin/env python3
"""
通义千问VL Provider - 阿里云视觉模型
"""

import requests
import base64
from typing import Dict, Any
import logging

logger = logging.getLogger('vision.qwen')

class QwenProvider:
    """通义千问VL视觉模型Provider"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化通义千问Provider

        Args:
            config: Provider配置
        """
        self.api_key = config.get('api_key', '')
        self.model = config.get('model', 'qwen-vl-max')
        self.base_url = config.get('base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        self.timeout = config.get('timeout', 30)

        if not self.api_key:
            raise ValueError("Qwen API key is required")

    def describe_image(self, image_data: bytes, prompt: str = "请详细描述这张图片的内容") -> str:
        """
        调用通义千问VL描述图片

        Args:
            image_data: 图片二进制数据
            prompt: 提示词

        Returns:
            图片描述文字
        """
        # 编码图片为base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')

        # 构建请求
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.3
        }

        logger.info(f"Calling Qwen API: {self.model}")

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
            response.raise_for_status()

            result = response.json()
            choices = result.get('choices', [])

            if not choices:
                raise ValueError("Empty response from Qwen")

            description = choices[0].get('message', {}).get('content', '')

            if not description:
                raise ValueError("Empty content in Qwen response")

            logger.info(f"Qwen response length: {len(description)} chars")
            return description

        except requests.exceptions.RequestException as e:
            logger.error(f"Qwen API error: {e}")
            raise RuntimeError(f"Qwen API error: {e}")

    def is_available(self) -> bool:
        """
        检查通义千问是否可用

        Returns:
            是否可用
        """
        if not self.api_key:
            return False

        try:
            url = f"{self.base_url}/models"
            headers = {
                "Authorization": f"Bearer {self.api_key}"
            }
            response = requests.get(url, headers=headers, timeout=5)
            return response.status_code == 200
        except Exception:
            return False

    def list_models(self) -> list:
        """
        列出可用的视觉模型

        Returns:
            模型列表
        """
        if not self.api_key:
            return []

        try:
            url = f"{self.base_url}/models"
            headers = {
                "Authorization": f"Bearer {self.api_key}"
            }
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code == 200:
                models = response.json().get('data', [])
                # 过滤视觉模型
                vision_keywords = ['vl', 'vision', 'visual']
                vision_models = [
                    m['id'] for m in models
                    if any(keyword in m['id'].lower() for keyword in vision_keywords)
                ]
                return vision_models
            return []
        except Exception:
            return []
