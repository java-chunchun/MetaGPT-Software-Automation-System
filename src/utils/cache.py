import hashlib
import json
import time
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class LLMCache:
    def __init__(self, cache_dir: str, ttl: int = 3600, enabled: bool = True):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ttl = ttl
        self.enabled = enabled

    def _get_cache_key(self, system_prompt: str, user_prompt: str, model: str) -> str:
        content = json.dumps({
            "system": system_prompt,
            "user": user_prompt,
            "model": model,
        }, ensure_ascii=False, sort_keys=True)
        return hashlib.md5(content.encode("utf-8")).hexdigest()

    def _get_cache_path(self, cache_key: str) -> Path:
        return self.cache_dir / f"{cache_key}.json"

    def get(self, system_prompt: str, user_prompt: str, model: str) -> Optional[str]:
        if not self.enabled:
            return None

        cache_key = self._get_cache_key(system_prompt, user_prompt, model)
        cache_path = self._get_cache_path(cache_key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cache_data = json.load(f)

            if time.time() - cache_data["timestamp"] > self.ttl:
                logger.debug(f"缓存已过期: {cache_key}")
                cache_path.unlink()
                return None

            logger.info(f"缓存命中: {cache_key}")
            return cache_data["content"]

        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"读取缓存失败: {e}")
            cache_path.unlink()
            return None

    def set(self, system_prompt: str, user_prompt: str, model: str, content: str) -> None:
        if not self.enabled:
            return

        cache_key = self._get_cache_key(system_prompt, user_prompt, model)
        cache_path = self._get_cache_path(cache_key)

        cache_data = {
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "model": model,
            "content": content,
            "timestamp": time.time(),
        }

        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
            logger.debug(f"缓存已保存: {cache_key}")
        except Exception as e:
            logger.warning(f"保存缓存失败: {e}")

    def clear(self) -> int:
        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
            count += 1
        logger.info(f"已清除 {count} 个缓存文件")
        return count

    def get_stats(self) -> dict:
        total = 0
        total_size = 0
        for cache_file in self.cache_dir.glob("*.json"):
            total += 1
            total_size += cache_file.stat().st_size

        return {
            "total": total,
            "total_size_bytes": total_size,
            "ttl": self.ttl,
            "enabled": self.enabled,
        }
