import os
import unittest
from unittest.mock import patch

from models.projects import Project
from services.ai_generate import generate_content
from services.model_capability.adapter import build_generation_request, resolve_style_profile, resolve_target_mode
from services.model_capability.schemas import TargetMode


class AiGenerationFlowTests(unittest.IsolatedAsyncioTestCase):
    async def test_generate_content_falls_back_to_demo(self):
        project = Project(
            id=1,
            project_code="I-1",
            name="苗族古歌",
            title="苗族古歌",
            category="民间文学",
            publish_time="2006(第一批)",
            region="贵州省",
            declare_area="贵州省台江县",
            protect_unit="台江县非物质文化遗产保护中心",
            content="苗族古歌是苗族人民世代口耳相传的重要文化遗产，记录了民族记忆与文化智慧。",
        )
        with patch.dict(
            os.environ,
            {
                "LLM_API_KEY": "",
                "LLM_BASE_URL": "",
                "LLM_MODEL": "",
                "FY_LOCAL_MODEL_PATH": "",
                "FY_LOCAL_MODEL_MODULE": "__missing_local_model__",
                "FY_LOCAL_MODEL_FUNCTION": "",
            },
            clear=False,
        ):
            result = await generate_content(
                project=project,
                generation_style="种草笔记风",
                prompt="做成适合社交平台传播的版本",
            )

        self.assertEqual(result.provider, "demo")
        self.assertEqual(result.generation_style, "种草笔记风")
        self.assertIn("苗族古歌", result.generated_content)
        self.assertIn("值得被记住", result.generated_content)

    async def test_generate_content_supports_rewriting_previous_version(self):
        project = Project(
            id=3,
            project_code="I-3",
            name="傣族织锦技艺",
            title="傣族织锦技艺",
            category="传统技艺",
            publish_time="2014(第四批)",
            region="云南省",
            declare_area="云南省西双版纳州",
            protect_unit="西双版纳州非物质文化遗产保护中心",
            content="项目原始介绍",
        )
        previous_version = "这是一版已经生成过的文案，希望再精炼一点、节奏更好。"
        with patch.dict(
            os.environ,
            {
                "LLM_API_KEY": "",
                "LLM_BASE_URL": "",
                "LLM_MODEL": "",
                "FY_LOCAL_MODEL_PATH": "",
                "FY_LOCAL_MODEL_MODULE": "__missing_local_model__",
                "FY_LOCAL_MODEL_FUNCTION": "",
            },
            clear=False,
        ):
            result = await generate_content(
                project=project,
                generation_style="纪录片解说风",
                prompt="再凝练一点",
                source_content=previous_version,
            )

        self.assertEqual(result.provider, "demo")
        self.assertIn("再凝练一点", result.generated_content)

    def test_build_generation_request_keeps_style_profile(self):
        project = Project(
            id=2,
            project_code="X-2",
            name="测试项目",
            title="测试项目",
            category="传统技艺",
            content="数据库里的原文",
        )
        request = build_generation_request(
            project=project,
            prompt="更有讲述感",
            generation_type="任意值",
            style="自然、生动",
            style_profile="治愈暖心风",
        )
        self.assertEqual(request.source_text, "数据库里的原文")
        self.assertEqual(request.target_mode, TargetMode.STYLED_REWRITE)
        self.assertEqual(request.style_profile, "治愈暖心风")
        self.assertEqual(request.instruction, "更有讲述感")

    def test_build_generation_request_uses_external_source_text(self):
        project = Project(
            id=4,
            project_code="X-4",
            name="测试项目二",
            title="测试项目二",
            category="传统美术",
            content="项目原始内容",
        )
        request = build_generation_request(
            project=project,
            prompt="继续润色",
            generation_type="任意值",
            style="自然、生动",
            style_profile="纪录片解说风",
            text="上一版改写内容",
        )
        self.assertEqual(request.source_text, "上一版改写内容")

    def test_resolve_target_mode_is_single_mode(self):
        self.assertEqual(resolve_target_mode("短视频脚本"), TargetMode.STYLED_REWRITE)
        self.assertEqual(resolve_target_mode("儿童故事"), TargetMode.STYLED_REWRITE)

    def test_resolve_style_profile_alias(self):
        label, instruction = resolve_style_profile("纪录片")
        self.assertEqual(label, "纪录片解说风")
        self.assertIn("庄重", instruction or "")


if __name__ == "__main__":
    unittest.main()
