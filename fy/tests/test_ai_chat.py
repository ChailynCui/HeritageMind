import os
import unittest
from unittest.mock import patch

from models.projects import Project
from services.ai_chat import _rank_projects, chat_reply


class AiChatTests(unittest.IsolatedAsyncioTestCase):
    async def test_chat_reply_falls_back_to_demo_without_llm(self):
        with patch.dict(
            os.environ,
            {
                "LLM_API_KEY": "",
                "LLM_BASE_URL": "",
                "LLM_MODEL": "",
                "WEB_SEARCH_PROVIDER": "",
                "WEB_SEARCH_API_KEY": "",
            },
            clear=False,
        ):
            result = await chat_reply(
                messages=[{"role": "user", "content": "介绍一下苗族古歌"}],
                use_rag=False,
            )

        self.assertEqual(result.provider, "demo")
        self.assertEqual(result.sources, [])
        self.assertIn("LLM_API_KEY", result.reply)

    async def test_chat_reply_mentions_web_search_config_when_requested(self):
        with patch.dict(
            os.environ,
            {
                "LLM_API_KEY": "",
                "LLM_BASE_URL": "",
                "LLM_MODEL": "",
                "WEB_SEARCH_PROVIDER": "",
                "WEB_SEARCH_API_KEY": "",
            },
            clear=False,
        ):
            result = await chat_reply(
                messages=[{"role": "user", "content": "给我几个可以验证的网页链接"}],
                use_rag=False,
                use_web_search=True,
            )

        self.assertEqual(result.provider, "demo")
        self.assertIn("WEB_SEARCH_API_KEY", result.reply)

    def test_rank_projects_prefers_project_name_hit(self):
        projects = [
            Project(
                id=1,
                project_code="I-1",
                name="苗族古歌",
                title="苗族古歌",
                category="民间文学",
                region="贵州省",
                content="苗族古歌是苗族口头传统的重要组成部分。",
            ),
            Project(
                id=2,
                project_code="I-2",
                name="侗族大歌",
                title="侗族大歌",
                category="传统音乐",
                region="贵州省",
                content="资料中提到苗族古歌，但主题并不是它。",
            ),
        ]

        ranked = _rank_projects(projects, query="苗族古歌介绍")

        self.assertEqual(ranked[0].id, 1)


if __name__ == "__main__":
    unittest.main()
