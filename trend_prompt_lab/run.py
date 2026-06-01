from __future__ import annotations

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
for candidate in (REPO_ROOT, BACKEND_ROOT):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from app.template_loader import get_active_template, load_app_template, resolve_template_file
from liberty_halftime.agent import RunnerChatCompletionsAdapter, configure_openai_client
from liberty_halftime.config import load_config


DEFAULT_PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"


@dataclass(frozen=True)
class PromptBundle:
    agent_instructions: str
    adapter_instructions: str
    runtime_prompt_template: str


@dataclass(frozen=True)
class LabRunResult:
    markdown: str
    final_model_input: str
    raw_model_output: str
    debug_dir: Path | None


def _read_required_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Prompt file is empty: {path}")
    return text


def _active_template(template_name: str | None):
    return load_app_template(template_name) if template_name else get_active_template()


def _resolve_prompt_path(prompts_dir: Path, override_path: Path | None, file_name: str) -> Path:
    return override_path if override_path is not None else prompts_dir / file_name


def _render_prompt_template(raw_text: str, *, template_name: str | None, file_path: Path) -> str:
    template = _active_template(template_name)
    target_team = getattr(template, "target_team", None)
    halftime = getattr(template, "halftime", None)
    aliases = [str(alias) for alias in list(getattr(target_team, "aliases", []) or []) if str(alias)]
    if not aliases:
        alias_list = str(getattr(target_team, "name", "") or "Target Team")
    elif len(aliases) == 1:
        alias_list = aliases[0]
    elif len(aliases) == 2:
        alias_list = f"{aliases[0]} and {aliases[1]}"
    else:
        alias_list = f"{', '.join(aliases[:-1])}, and {aliases[-1]}"
    replacements = {
        "[[TARGET_TEAM_NAME]]": str(getattr(target_team, "name", "") or "Target Team"),
        "[[TARGET_TEAM_ABBR]]": str(getattr(target_team, "abbr", "") or ""),
        "[[TARGET_TEAM_ALIASES]]": ", ".join(aliases),
        "[[TARGET_TEAM_ALIAS_LIST]]": alias_list,
        "[[TARGET_TEAM_REFERENCE]]": str(aliases[0] if aliases else getattr(target_team, "name", "") or "Target Team"),
        "[[HALFTIME_AGENT_NAME]]": str(getattr(halftime, "agent_name", "") or "Trend Analyst"),
        "[[FILE_PATH]]": str(file_path),
    }
    rendered = raw_text
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered.strip()


def load_prompt_bundle(
    *,
    prompts_dir: Path,
    template_name: str | None = None,
    file_path: Path | None = None,
    agent_prompt_path: Path | None = None,
    adapter_prompt_path: Path | None = None,
    runtime_prompt_path: Path | None = None,
) -> PromptBundle:
    resolved_file_path = file_path or Path("game_essential.json")
    agent_text = _read_required_text(
        _resolve_prompt_path(prompts_dir, agent_prompt_path, "halftime_agent_instructions.md")
    )
    adapter_text = _read_required_text(
        _resolve_prompt_path(prompts_dir, adapter_prompt_path, "halftime_adapter_instructions.md")
    )
    runtime_text = _read_required_text(
        _resolve_prompt_path(prompts_dir, runtime_prompt_path, "halftime_runtime_prompt.md")
    )
    return PromptBundle(
        agent_instructions=_render_prompt_template(
            agent_text,
            template_name=template_name,
            file_path=resolved_file_path,
        ),
        adapter_instructions=_render_prompt_template(
            adapter_text,
            template_name=template_name,
            file_path=resolved_file_path,
        ),
        runtime_prompt_template=_render_prompt_template(
            runtime_text,
            template_name=template_name,
            file_path=resolved_file_path,
        ),
    )


def load_baseline_markdown(*, baseline_path: Path | None, template_name: str | None) -> str:
    if baseline_path is not None:
        return baseline_path.read_text(encoding="utf-8").strip()
    template = _active_template(template_name)
    relative_path = str(template.knowledge.baseline_report or "").strip()
    if not relative_path:
        return ""
    resolved_path = resolve_template_file(template_name, relative_path)
    return resolved_path.read_text(encoding="utf-8").strip()


def build_runtime_prompt_text(
    *,
    runtime_prompt_template: str,
    game_essential_path: Path,
    source_payload: dict[str, object],
    baseline_markdown: str,
) -> str:
    required_context = {
        "source_payload": source_payload,
        "baseline_report": baseline_markdown,
    }
    return (
        f"{runtime_prompt_template.rstrip()}\n\n"
        f"Required context bundle:\n{json.dumps(required_context, ensure_ascii=False)}"
    )


def build_final_model_input(*, prompt_bundle: PromptBundle, runtime_prompt_text: str) -> str:
    return (
        f"{prompt_bundle.agent_instructions}\n\n"
        f"{prompt_bundle.adapter_instructions}\n\n"
        "Available tools:\n\n\n"
        f"Conversation state:\n1. User message: {runtime_prompt_text}\n"
    )


async def _request_completion(*, final_model_input: str) -> tuple[str, str]:
    config = load_config()
    client = configure_openai_client()
    response = await client.chat.completions.create(
        model=config.model,
        messages=[{"role": "user", "content": final_model_input}],
    )
    raw_output = response.choices[0].message.content or ""
    parser = RunnerChatCompletionsAdapter(model=config.model, openai_client=client)
    markdown = parser.extract_final_markdown_report(raw_output)
    return markdown, raw_output


def _write_debug_artifacts(
    *,
    output_dir: Path,
    prompt_bundle: PromptBundle,
    runtime_prompt_text: str,
    final_model_input: str,
    raw_model_output: str,
    source_payload: dict[str, object],
    baseline_markdown: str,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "halftime_agent_instructions.md").write_text(
        prompt_bundle.agent_instructions,
        encoding="utf-8",
    )
    (output_dir / "halftime_adapter_instructions.md").write_text(
        prompt_bundle.adapter_instructions,
        encoding="utf-8",
    )
    (output_dir / "halftime_runtime_prompt.md").write_text(
        prompt_bundle.runtime_prompt_template,
        encoding="utf-8",
    )
    (output_dir / "baseline_report.md").write_text(baseline_markdown, encoding="utf-8")
    (output_dir / "source_payload.json").write_text(
        json.dumps(source_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "rendered_runtime_prompt.txt").write_text(runtime_prompt_text, encoding="utf-8")
    (output_dir / "final_model_input.txt").write_text(final_model_input, encoding="utf-8")
    (output_dir / "raw_model_output.txt").write_text(raw_model_output, encoding="utf-8")


def run_lab(
    *,
    game_essential_path: Path,
    baseline_path: Path | None = None,
    prompts_dir: Path = DEFAULT_PROMPTS_DIR,
    output_dir: Path | None = None,
    template_name: str | None = None,
    agent_prompt_path: Path | None = None,
    adapter_prompt_path: Path | None = None,
    runtime_prompt_path: Path | None = None,
) -> LabRunResult:
    source_payload = json.loads(game_essential_path.read_text(encoding="utf-8"))
    baseline_markdown = load_baseline_markdown(
        baseline_path=baseline_path,
        template_name=template_name,
    )
    prompt_bundle = load_prompt_bundle(
        prompts_dir=prompts_dir,
        template_name=template_name,
        file_path=game_essential_path,
        agent_prompt_path=agent_prompt_path,
        adapter_prompt_path=adapter_prompt_path,
        runtime_prompt_path=runtime_prompt_path,
    )
    runtime_prompt_text = build_runtime_prompt_text(
        runtime_prompt_template=prompt_bundle.runtime_prompt_template,
        game_essential_path=game_essential_path,
        source_payload=source_payload,
        baseline_markdown=baseline_markdown,
    )
    final_model_input = build_final_model_input(
        prompt_bundle=prompt_bundle,
        runtime_prompt_text=runtime_prompt_text,
    )
    markdown, raw_model_output = asyncio.run(
        _request_completion(final_model_input=final_model_input)
    )
    if output_dir is not None:
        _write_debug_artifacts(
            output_dir=output_dir,
            prompt_bundle=prompt_bundle,
            runtime_prompt_text=runtime_prompt_text,
            final_model_input=final_model_input,
            raw_model_output=raw_model_output,
            source_payload=source_payload,
            baseline_markdown=baseline_markdown,
        )
    return LabRunResult(
        markdown=markdown,
        final_model_input=final_model_input,
        raw_model_output=raw_model_output,
        debug_dir=output_dir,
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the trend prompt lab against the configured model."
    )
    parser.add_argument("--game-essential", required=True, type=Path, help="Path to game_essential.json")
    parser.add_argument("--baseline", type=Path, help="Optional baseline markdown override")
    parser.add_argument("--template", help="Optional template id, for example default, wcba, or ncaa")
    parser.add_argument(
        "--prompts-dir",
        type=Path,
        default=DEFAULT_PROMPTS_DIR,
        help="Directory that contains halftime_agent_instructions.md, halftime_adapter_instructions.md, and halftime_runtime_prompt.md",
    )
    parser.add_argument("--output-dir", type=Path, help="Optional directory for debug artifacts")
    parser.add_argument("--agent-prompt", type=Path, help="Optional custom agent prompt file")
    parser.add_argument("--adapter-prompt", type=Path, help="Optional custom adapter prompt file")
    parser.add_argument("--runtime-prompt", type=Path, help="Optional custom runtime prompt file")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        result = run_lab(
            game_essential_path=args.game_essential,
            baseline_path=args.baseline,
            prompts_dir=args.prompts_dir,
            output_dir=args.output_dir,
            template_name=args.template,
            agent_prompt_path=args.agent_prompt,
            adapter_prompt_path=args.adapter_prompt,
            runtime_prompt_path=args.runtime_prompt,
        )
    except Exception as exc:
        print(f"trend_prompt_lab error: {exc}", file=sys.stderr)
        return 1
    print(result.markdown)
    if result.debug_dir is not None:
        print(f"\n[debug artifacts] {result.debug_dir}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
