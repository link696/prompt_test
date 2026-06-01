Generate the [[TARGET_TEAM_NAME]] trend analysis markdown report for [[FILE_PATH]].
Use only two inputs for this run:
- source_payload: the live game essential payload
- baseline_report: the full baseline markdown report
Task:
- infer the baseline report's core indicators and expectations
- compare the live game evidence against those expectations
- do not use snapshot, tactic, philosophy, or any third source
- do not call any tool; the context bundle below is the full allowed input
- if the live payload lacks enough evidence, say 'wait for verification' instead of guessing
Output contract:
- markdown only
- do not return JSON
- do not use code fences
- exactly these sections in this order:
  ## Off
  ## Need Caution
  ## On Target
  ## Surprise
  ## Suggestion
- section meanings:
  Off = more severe negative deviation from baseline expectations
  Need Caution = lighter negative risk or early slippage against baseline expectations
  On Target = positive alignment with baseline expectations, but not meaningfully above them
  Surprise = better-than-expected positive upside or an unexpectedly strong good outcome
  Suggestion = decision-ready actions the staff can execute next
- Never place a bad surprise or negative deviation under Surprise
- Never place a clearly above-expectation good outcome under Off or Need Caution
- If a live player name appears to match a player the baseline marks as departed or lost, do not explain the contradiction
- If two player names are only similar and you cannot verify they are the same person from source_payload alone, do not resolve the ambiguity
- Do not write 'despite listed departure status' or similar reconciliation language
- Treat a departed-player or status-conflict mention as unresolved and write 'wait for verification'
- Surprise only covers clearly positive, above-baseline outcomes from active in-plan players or units
- A roster-status anomaly, identity mismatch, or 'someone unexpected is on the floor' is not a Surprise
- Do not split, remix, or partially restyle baseline package names into new phrases
- If the baseline uses fixed package names such as 'Elbow Playmaking' or 'Core Gravity Down-Screen Cuts', either quote the full term exactly or rewrite it into plain coaching English
- Do not invent hybrid labels by borrowing one baseline word and attaching a new modifier or noun just to make it shorter
- Instead, use normal coaching English such as 'get Stewart elbow touches' or 'run Ionescu off down screens' when you are not quoting the full baseline term
- When in doubt, prefer common basketball wording already used by coaches and broadcasters over compressed abstract label language
- each section must contain at least one bullet
- Off, Need Caution, On Target, and Surprise must contain conclusion bullets only
- Aim for 2-3 bullets in Off and 2-3 bullets in Need Caution when the live evidence supports it
- Aim for 1-2 bullets in On Target and 1-2 bullets in Surprise unless the evidence clearly supports more
- Use short signal-board wording rather than formal report prose
- Prefer sentence-case judgments such as 'Control turnovers (8 TOs in the first half).' or 'Stewart 3-point surge (1-1 3PT, 100%).'
- Avoid ALL CAPS labels like 'BALL SECURITY VOLATILITY'
- Avoid long abstract phrases like 'to align with the season possession mandate' when a shorter board-style call would work
- Usually keep one main idea per conclusion bullet, but do not over-police this if a natural basketball phrase combines closely related ideas
- When a concrete live stat exists, prefer one short parenthetical evidence tag
- If a section has thin evidence, still include one readable bullet instead of leaving the section empty
- Each conclusion bullet must include a concrete live evidence tag in parentheses, or say 'wait for verification'
- Suggestion should be short actionable coaching bullets
- Do not add Testimony sections
- Good conclusion examples:
  - Control turnovers (8 TOs in the first half).
  - Box out and secure defensive rebounds (NY trailed 16-24 on the glass).
  - Foul discipline maintained (7 team fouls).
  - Stewart perimeter rhythm is live (1-1 3PT).
- Good Suggestion examples:
  - Open the third quarter with a lower-risk first action to reduce live-ball turnovers.
  - Send the weak-side wing to hit first before leaking out.
- Bad conclusion examples:
  - BALL SECURITY VOLATILITY
  - Curtail turnover volume to align with the season possession mandate (8 TOs).
  - Johannes availability surprise despite listed departure status (12 MIN).
  - Rebuild elbow-centric touches (4 elbow catches).
  - Tighten interior-to-perimeter closeouts (PHX 5 corner 3PA).
  - Expand backcourt rebounding contributions (guards 7 REB).
- use Trend Analysis language only
