#!/usr/bin/env python3
"""
配置管理模块
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

# 默认配置
DEFAULT_CONFIG = {
    'default_provider': 'ollama',
    'providers': {
        'ollama': {
            'enabled': True,
            'base_url': 'http://localhost:11434',
            'model': 'qwen2.5vl:3b',
            'timeout': 30
        },
        'qwen': {
            'enabled': False,
            'api_key': '',
            'model': 'qwen-vl-max',
            'base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
            'timeout': 30
        }
    },
    'cache': {
        'enabled': True,
        'ttl': 3600,
        'max_size': 1000,
        'directory': '~/.cache/vision-skill'
    },
    'image': {
        'max_size': 10 * 1024 * 1024,  # 10MB
        'max_dimension': 4096,
        'quality': 85,
        'format': 'jpeg'
    }
}

def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    加载配置文件

    Args:
        config_path: 配置文件路径，如果为None则使用默认路径

    Returns:
        配置字典
    """
    if config_path is None:
        # 按优先级查找配置文件
        search_paths = [
            Path.cwd() / 'vision-config.yaml',
            Path.cwd() / '.vision-config.yaml',
            Path('~/.claude/skills/vision-skill/config.yaml').expanduser(),
            Path('~/.config/vision-skill/config.yaml').expanduser(),
        ]

        for path in search_paths:
            if path.exists():
                config_path = str(path)
                break

    if config_path and Path(config_path).exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            user_config = yaml.safe_load(f) or {}
        # 合并默认配置和用户配置
        config = _merge_config(DEFAULT_CONFIG, user_config)
    else:
        config = DEFAULT_CONFIG.copy()

    # 处理环境变量
    config = _resolve_env_vars(config)

    return config

def _merge_config(default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
    """
    深度合并配置
    """
    result = default.copy()

    for key, value in user.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _merge_config(result[key], value)
        else:
            result[key] = value

    return result

def _resolve_env_vars(config: Any) -> Any:
    """
    递归解析配置中的环境变量
    """
    if isinstance(config, dict):
        return {k: _resolve_env_vars(v) for k, v in config.items()}
    elif isinstance(config, list):
        return [_resolve_env_vars(item) for item in config]
    elif isinstance(config, str) and config.startswith('${') and config.endswith('}'):
        env_var = config[2:-1]
        return os.environ.get(env_var, '')
    return config

def get_provider_config(config: Dict[str, Any], provider_name: str) -> Dict[str, Any]:
    """
    获取指定Provider的配置

    Args:
        config: 完整配置
        provider_name: Provider名称

    Returns:
        Provider配置
    """
    return config.get('providers', {}).get(provider_name, {})
