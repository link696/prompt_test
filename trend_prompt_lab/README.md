# Trend Prompt Lab

`trend_prompt_lab` is a minimal root-level CLI for testing the real trend-report generation prompt chain without editing the production template files.

It lets you edit these three prompt layers locally:
- `prompts/halftime_agent_instructions.md`
- `prompts/halftime_adapter_instructions.md`
- `prompts/halftime_runtime_prompt.md`

The lab then:
- loads a required `game_essential.json`
- loads either a custom baseline markdown file or the current template baseline
- sends the combined prompt to the configured model from the repository `.env`
- prints the generated trend report markdown
- optionally saves debug artifacts

## Usage

```bash
python trend_prompt_lab/run.py \
  --game-essential /abs/path/to/game_essential.json \
  --baseline /abs/path/to/baseline.md \
  --output-dir /abs/path/to/debug
```

If you want to use a different template baseline:

```bash
python trend_prompt_lab/run.py \
  --game-essential /abs/path/to/game_essential.json \
  --template wcba
```

If you want debug artifacts, the lab writes:
- `final_model_input.txt`
- `raw_model_output.txt`
- `rendered_runtime_prompt.txt`
- `source_payload.json`
- the rendered prompt layer copies

## Notes

- The lab is intentionally narrow: it only targets trend-report generation.
- It does not cover trend-chat follow-up prompts.
- It uses the repository `.env` model settings via the existing halftime runtime configuration.
