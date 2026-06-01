from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace


REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = REPO_ROOT / "backend"
for candidate in (REPO_ROOT, BACKEND_ROOT):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from liberty_halftime.config import HalftimeConfig
from trend_prompt_lab import run as run_module


class FakeCompletions:
    async def create(self, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="""# Trend Analysis - New York Liberty vs Phoenix Mercury

## Off
- Control turnovers (8 TOs in the first half).

## Need Caution
- Improve free throw accuracy (75% FT).

## On Target
- Foul discipline maintained (7 team fouls).

## Surprise
- Stewart 3-point surge (1-1 3PT, 100%).

## Suggestion
- Open the third quarter with a lower-risk first action to reduce live-ball turnovers.
"""
                    )
                )
            ],
            usage=SimpleNamespace(
                prompt_tokens=123,
                completion_tokens=45,
                total_tokens=168,
                prompt_tokens_details=SimpleNamespace(cached_tokens=0),
                completion_tokens_details=SimpleNamespace(reasoning_tokens=0),
            ),
        )


class FakeChat:
    def __init__(self) -> None:
        self.completions = FakeCompletions()


class FakeClient:
    def __init__(self) -> None:
        self.chat = FakeChat()


def test_load_prompt_bundle_reads_lab_prompt_files(tmp_path: Path) -> None:
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    (prompts_dir / "halftime_agent_instructions.md").write_text("agent", encoding="utf-8")
    (prompts_dir / "halftime_adapter_instructions.md").write_text("adapter", encoding="utf-8")
    (prompts_dir / "halftime_runtime_prompt.md").write_text(
        "runtime [[FILE_PATH]]",
        encoding="utf-8",
    )

    target_path = tmp_path / "sample_game.json"
    bundle = run_module.load_prompt_bundle(prompts_dir=prompts_dir, file_path=target_path)

    assert bundle.agent_instructions == "agent"
    assert bundle.adapter_instructions == "adapter"
    assert bundle.runtime_prompt_template == f"runtime {target_path}"


def test_load_baseline_markdown_uses_override_before_template(
    tmp_path: Path,
    monkeypatch,
) -> None:
    override_path = tmp_path / "baseline.md"
    override_path.write_text("# Override baseline", encoding="utf-8")

    monkeypatch.setattr(
        run_module,
        "resolve_template_file",
        lambda template_name, relative_path: tmp_path / "default-baseline.md",
    )
    (tmp_path / "default-baseline.md").write_text("# Default baseline", encoding="utf-8")

    baseline = run_module.load_baseline_markdown(
        baseline_path=override_path,
        template_name="default",
    )

    assert baseline == "# Override baseline"


def test_run_lab_with_fake_client_returns_markdown_and_debug_artifacts(
    tmp_path: Path,
    monkeypatch,
) -> None:
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    (prompts_dir / "halftime_agent_instructions.md").write_text("Agent prompt", encoding="utf-8")
    (prompts_dir / "halftime_adapter_instructions.md").write_text("Adapter prompt", encoding="utf-8")
    (prompts_dir / "halftime_runtime_prompt.md").write_text(
        "Runtime prompt for [[FILE_PATH]].",
        encoding="utf-8",
    )
    baseline_path = tmp_path / "baseline.md"
    baseline_path.write_text("# Baseline", encoding="utf-8")
    game_path = tmp_path / "game_essential.json"
    game_path.write_text(
        '{"event_id":"401736147","gameInfo":{"homeTeam":{"shortDisplayName":"Liberty"}}}',
        encoding="utf-8",
    )

    monkeypatch.setattr(run_module, "configure_openai_client", lambda: FakeClient())
    monkeypatch.setattr(
        run_module,
        "load_config",
        lambda: HalftimeConfig(
            base_url="https://example.test/v1",
            api_key="secret",
            model="gemini-test",
            embedding_model=None,
        ),
    )

    result = run_module.run_lab(
        game_essential_path=game_path,
        baseline_path=baseline_path,
        prompts_dir=prompts_dir,
        output_dir=tmp_path / "debug",
        template_name="default",
    )

    assert result.markdown.startswith("# Trend Analysis")
    assert "## Off" in result.markdown
    assert "Conversation state:" in result.final_model_input
    assert (tmp_path / "debug" / "final_model_input.txt").is_file()
    assert (tmp_path / "debug" / "raw_model_output.txt").is_file()
