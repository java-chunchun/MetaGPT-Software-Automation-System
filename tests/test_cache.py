import os
import sys
import pytest
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from utils.cache import LLMCache


class TestLLMCache:
    def test_cache_init(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), ttl=3600, enabled=True)
        assert cache.enabled is True
        assert cache.ttl == 3600

    def test_cache_disabled(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), enabled=False)
        assert cache.get("sys", "user", "model") is None

        cache.set("sys", "user", "model", "content")
        assert cache.get("sys", "user", "model") is None

    def test_cache_set_and_get(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), ttl=3600)
        system_prompt = "你是一个助手"
        user_prompt = "你好"
        model = "gpt-4"
        content = "你好！有什么可以帮助你的？"

        assert cache.get(system_prompt, user_prompt, model) is None

        cache.set(system_prompt, user_prompt, model, content)

        result = cache.get(system_prompt, user_prompt, model)
        assert result == content

    def test_cache_key_different_prompts(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), ttl=3600)

        cache.set("sys1", "user1", "model", "content1")
        cache.set("sys2", "user2", "model", "content2")

        assert cache.get("sys1", "user1", "model") == "content1"
        assert cache.get("sys2", "user2", "model") == "content2"
        assert cache.get("sys1", "user2", "model") is None

    def test_cache_key_different_models(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), ttl=3600)

        cache.set("sys", "user", "gpt-4", "content-gpt4")
        cache.set("sys", "user", "gpt-3.5", "content-gpt35")

        assert cache.get("sys", "user", "gpt-4") == "content-gpt4"
        assert cache.get("sys", "user", "gpt-3.5") == "content-gpt35"

    def test_cache_ttl_expiry(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), ttl=1)

        cache.set("sys", "user", "model", "content")
        assert cache.get("sys", "user", "model") == "content"

        time.sleep(1.1)
        assert cache.get("sys", "user", "model") is None

    def test_cache_clear(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"))

        for i in range(5):
            cache.set(f"sys{i}", f"user{i}", "model", f"content{i}")

        stats = cache.get_stats()
        assert stats["total"] == 5

        cleared = cache.clear()
        assert cleared == 5

        stats = cache.get_stats()
        assert stats["total"] == 0

    def test_cache_stats(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"), ttl=3600, enabled=True)

        stats = cache.get_stats()
        assert stats["total"] == 0
        assert stats["total_size_bytes"] == 0
        assert stats["ttl"] == 3600
        assert stats["enabled"] is True

        cache.set("sys", "user", "model", "test content")

        stats = cache.get_stats()
        assert stats["total"] == 1
        assert stats["total_size_bytes"] > 0

    def test_cache_chinese_content(self, temp_dir):
        cache = LLMCache(str(temp_dir / "cache"))
        content = "这是中文测试内容，包含特殊字符：！@#￥%……&*（）"

        cache.set("系统提示", "用户提示", "模型", content)
        result = cache.get("系统提示", "用户提示", "模型")

        assert result == content
