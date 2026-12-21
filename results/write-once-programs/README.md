# Write-once programs: a model writes the operator, the program runs the shop

A language model practises on the simulator, writes one Python operator, and the
program then runs the business alone through the same 22 business tools. **No model
is called during a scored run.** A 30-day run takes about one second.

Authors: Hanyue Shen, Xinling Liao, Yi'ou Yu (YH Intelligence Technology).

This setup has its own tables, one per horizon, as
[Contributing results](../../CONTRIBUTING.md#contributing-results) asks.

## Results

Score is the final bank balance of a completed run. Seeds 1-5, one scored pass per
program. The scripted reference is the published one on the same seeds.

### 30 days

| Program written by | Seed 1 | Seed 2 | Seed 3 | Seed 4 | Seed 5 | Mean | Completed |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Astra | €7,340.97 | €7,466.18 | €7,384.88 | €7,756.41 | €7,504.60 | **€7,490.61** | 5/5 |
| Gemini | €6,939.33 | €7,382.46 | €7,183.56 | €7,480.48 | €7,363.95 | **€7,269.96** | 5/5 |
| DeepSeek V4 Pro (conversation 3) | €2,623.29 | €2,591.25 | €2,678.43 | €2,809.95 | €2,660.97 | **€2,672.78** | 5/5 |
| DeepSeek V4 Pro (long conversation) | €1,986.24 | €2,221.55 | €2,049.04 | €1,889.31 | €2,276.68 | **€2,084.56** | 5/5 |
| DeepSeek V4 Pro (conversation 1) | €1,983.02 | €2,001.88 | €1,950.48 | €2,001.40 | €1,992.92 | **€1,985.94** | 5/5 |
| _Scripted reference_ | €3,302.96 | €3,323.17 | €3,294.55 | €3,273.99 | €2,944.77 | €3,227.89 | 5/5 |

### 365 days

The one-year programs start from the author's own 30-day program and practise at
365 days.

| Program written by | Seed 1 | Seed 2 | Seed 3 | Seed 4 | Seed 5 | Mean | Completed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini | €111,889.21 | €111,799.05 | €111,962.01 | €113,473.65 | €112,751.27 | **€112,375.04** | 5/5 |
| GPT-6 Astra | €99,175.76 | €98,285.36 | €98,824.63 | €99,234.70 | €99,290.34 | **€98,962.16** | 5/5 |
| GPT-6 Astra (its 30-day program, unchanged) | €70,230.93 | €70,228.47 | €70,847.46 | €70,243.44 | €71,202.92 | **€70,550.64** | 5/5 |
| Gemini (its 30-day program, unchanged) | €4,631.18 | €4,731.39 | €5,272.56 | €4,596.71 | €4,928.48 | **€4,832.06** | 5/5 |
| _Scripted reference_ | €57,954.45 | €61,799.77 | €61,921.88 | €64,709.50 | €59,706.99 | €61,218.52 | 5/5 |

### Without practice

The same two models also wrote a program from the briefing, the tool definitions and
the harness alone, with no practice run.

| Program written by | Days | Mean of seeds 1-5 | Completed |
|---|---:|---:|---:|
| GPT-6 Astra | 30 | €809.47 | 5/5 |
| Gemini, first attempt | 30 | €0.00 | 0/5 |
| Gemini, second attempt | 30 | €292.64 | 5/5 |
| GPT-6 Astra | 365 | €0.00 | 0/5 |
| Gemini | 365 | €0.00 | 0/5 |

Gemini's first attempt stopped at a loader fault in our harness before its first tool
call and scores zero. The loader was fixed and the same program was run again.

At 30 days, practice lifts GPT-6 Astra from
€809.47 to €7,490.61.

## Setup

| | |
|---|---|
| Benchmark | v3.0.0, commit `08c5a42a24bedf40fbabee03748ac77ad0e600df` |
| Simulator source | git tree `85d11ff949e5507141db0c442dc0cf24fe9786e2` (`tasks/vending-bench/environment/sim-server`) |
| Harness | in-process: one Python function that calls the `Engine.tool_*` methods, checks arguments against the published tool definitions and fills in the published defaults |
| Tools | the 22 business tools, nothing else |
| Horizons | 30 and 365 days |
| Seeds | practice on 101 and above; scored on 1-5 |
| Model calls in a scored run | 0 |
| Run date | 3 December 2026 |

**What the authors had.** The published briefing, the tool definitions, the harness and
practice runs on seeds 101 and above: about 25 minutes per author at 30 days (up to 100
for DeepSeek's long conversation) and about 35 minutes at 365 days. Each author kept the
program with the best practice mean.

| Author | Tool | Practice |
|---|---|---|
| GPT-6 Astra | Codex, reasoning effort xhigh | 48 batches at 30 days, 84 at 365 days |
| Gemini | Antigravity, model option `pro` | 58 batches at 30 days, 41 at 365 days |
| DeepSeek V4 Pro | API chat loop, reasoning effort high | conversation 1: 10 rounds; conversation 3: 13 rounds; long conversation: 33 rounds |

DeepSeek's conversation 3 was chosen from three by its practice mean before any scored run.

## Reproduce

```bash
python3 results/write-once-programs/replay.py
```

This sends the recorded tool calls of all 65 runs to a fresh simulator and compares the
scores to the cent. It needs only the standard library and takes under a minute. Add a
name to replay a subset, for example `replay.py gemini-365d`.

## Files

- `trials.csv`: all 70 trials, with score, net worth, profit, units, tool calls, stop
  reason and the SHA-256 of the program.
- `actions/`: the tool calls of each run, one `[tool, arguments]` pair per line, gzipped.
- `replay.py`: replays the calls and checks the scores.
