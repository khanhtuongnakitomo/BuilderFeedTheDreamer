"""Offline contract tests for the Track 2 harness. No Docker or gateway required."""

import base64
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from harbor.environments.base import ExecResult
from harbor.models.agent.context import AgentContext
from harbor.models.trajectories import Trajectory

from kit.team.agent import V1Agent


MODELS = "demo/v-swift, demo/v-flash, demo/v-pro"
KEY = "fake-key-for-the-offline-test"
FINISH = '{"action":"finish","summary":"Done"}'


def reply(content, response_id="r1"):
    return SimpleNamespace(
        id=response_id,
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(prompt_tokens=10, completion_tokens=4,
                              prompt_tokens_details=SimpleNamespace(cached_tokens=3)),
    )


class TestAgent(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, VNPTAI_MODELS=MODELS))
        self.logs = Path(self.enterContext(tempfile.TemporaryDirectory())) / "agent"
        self.trace = self.logs / "trajectory.json"
        self.environment = SimpleNamespace(exec=AsyncMock())
        self.context = AgentContext()
        self.client = self.enterContext(patch("kit.team.agent.AsyncOpenAI"))
        self.create = self.client.return_value.__aenter__.return_value.chat.completions.create = AsyncMock()

    async def solve(self, **opts):
        agent = V1Agent(
            logs_dir=self.logs, model_name="openai/demo/v-swift",
            base_url="https://gateway.invalid/v1", model_api_key_name="TEST_API_KEY",
            model_api_format="openai_chat_completions", extra_env={"TEST_API_KEY": KEY},
            **opts,
        )
        await agent.setup(self.environment)
        await agent.run("Complete the task.", self.environment, self.context)
        return agent

    async def test_shell_checkpoint_usage_and_redaction(self):
        shell = '{"action":"shell","command":"ls /app"}'
        self.create.side_effect = [reply(shell), reply(FINISH.replace("Done", KEY), "r2")]

        async def execute(command, timeout_sec):
            self.assertEqual(command, "ls /app")
            self.assertLessEqual(timeout_sec, 90)
            self.assertIn("r1", self.trace.read_text())
            return ExecResult(stdout=KEY + "x" * 14000, stderr="end", return_code=1)

        self.environment.exec.side_effect = execute
        agent = await self.solve()
        self.assertEqual(agent.to_agent_info().model_info.name, "demo/v-pro")
        self.assertEqual(self.client.call_args.kwargs["base_url"], "https://gateway.invalid/v1")
        request = self.create.await_args.kwargs
        self.assertEqual(request["model"], "demo/v-pro")
        self.assertFalse(request["stream"])
        feedback = request["messages"][-1]["content"]
        self.assertIn("exit=1", feedback)
        self.assertIn("end", feedback)
        self.assertLessEqual(len(feedback), 8000)
        self.assertNotIn(KEY, str(request))
        trace = self.trace.read_text(encoding="utf-8")
        self.assertNotIn(KEY, trace)
        steps = Trajectory.model_validate_json(trace).steps
        self.assertEqual([s.extra["response_id"] for s in steps], ["r1", "r2"])
        self.assertEqual(steps[0].message, shell)
        self.assertEqual(self.context.n_input_tokens, 20)
        self.assertEqual(self.context.n_output_tokens, 8)
        self.assertEqual(self.context.model_usage["demo/v-pro"].n_cache_tokens, 6)
        self.assertEqual(self.context.metadata["stop"], "finish")

    async def test_image_via_container_only(self):
        image = base64.b64encode(b"\x89PNG\r\n\x1a\nimage").decode()
        self.environment.exec.return_value = ExecResult(stdout=image, return_code=0)
        self.create.side_effect = [
            reply(json.dumps({"action": "image", "path": "/app/a $(whoami).png"})),
            reply(FINISH, "r2"),
        ]
        await self.solve(model_alias="v-swift")
        self.assertIn("'/app/a $(whoami).png'", self.environment.exec.await_args.kwargs["command"])
        request = self.create.await_args.kwargs
        self.assertEqual(request["model"], "demo/v-swift")
        block = request["messages"][-1]["content"][1]
        self.assertEqual(block["image_url"]["url"], "data:image/png;base64," + image)
        self.assertNotIn(image, self.trace.read_text())

    async def test_repair_bad_json_and_stop(self):
        self.create.side_effect = [reply("bad") for _ in range(9)]
        await self.solve(max_steps=8)
        self.assertEqual(self.create.await_count, 8)
        messages = self.create.await_args.kwargs["messages"]
        self.assertEqual(len(messages), 12)
        self.assertIn("Invalid action", messages[-1]["content"])
        self.environment.exec.assert_not_awaited()
        self.assertEqual(self.context.metadata["stop"], "max_steps")

    async def test_unknown_alias_is_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError, "model_alias"):
            await self.solve(model_alias="unknown")
        self.client.assert_not_called()

    async def test_gateway_failure_propagates_and_keeps_last_checkpoint(self):
        self.create.side_effect = [reply("invalid"), ConnectionError("gateway failure")]
        with self.assertRaises(ConnectionError):
            await self.solve()
        self.assertEqual(len(Trajectory.model_validate_json(self.trace.read_text()).steps), 1)
