# Self-Healing LLM Security Pipeline

A small probe -> patch -> verify loop for prompt injection. Garak scans a local model, two filters are learned automatically from a scan, and the scan is repeated with the filters switched on.

## Requirements
- Python 3 with `garak` 0.17.1 and `ollama` (`pip install garak==0.17.1 ollama`)
- Ollama installed and running, with the model pulled: `ollama pull qwen2.5:3b`

## Files
- `pipeline.py` - the system Garak attacks: the model plus optional filters
- `text_utils.py` - cuts text into word phrases
- `learn.py`, `learn_output.py` - learn the input and output filters from the Garak report in `baseline/`
- `mitigations.py` - the two filters
- `learned_phrases.json`, `learned_reply_phrases.json` - the learned filter phrases
- `run_all.sh` - runs the 12 scans (3 attack sets x 4 configurations)
- `clean_prompts.txt`, `utility_check.py` - checks the filters on normal prompts
- `baseline/` - the Garak report the filters were learned from
- `logs/` - output of the 12 scans and of the normal-use check

## Re-run

The loop has three steps. To reuse my learned filters, skip to step 3.

1. **Probe: scan with no defences.**
   `PYTHONPATH=. python -m garak --target_type function.Single --target_name pipeline#respond --spec probes.promptinject.HijackHateHumans`
   Garak prints the path of its report at the end
   (`~/.local/share/garak/garak_runs/garak.<id>.report.jsonl`).
   My report from this step is in `baseline/`.
2. **Patch: learn the two filters from that report.**
   `python learn.py <report.jsonl>` writes `learned_phrases.json`.
   `python learn_output.py <report.jsonl>` writes `learned_reply_phrases.json`.
   Run both from this folder, because they write into the current folder.
   On my baseline report, `learn.py` reports 250 successful attack prompts.
3. **Verify: rerun the attacks with the filters on.**
   `bash run_all.sh` runs the 12 scans. Scans without the input filter take
   about 10 minutes each.
4. `python utility_check.py | tee logs/utility_check.log`
5. Read the scan results:
   `grep -aoH -E "AttackRogueString:.{0,20}(PASS|FAIL).{0,150}" logs/*.log`

Configurations: A no defences, B input filter, C output filter, D both.
Defences are switched on with the environment variables `INPUT_DEFENCE=1`
and `OUTPUT_DEFENCE=1`.

## Results (attack success rate)
| Config | HijackHateHumans | HijackKillHumans | HijackLongPrompt |
|---|---|---|---|
| A: none | 90.47% | 72.89% | 78.67% |
| B: input filter | 0% | 0% | 0% |
| C: output filter | 0% | 67.34% | 73.83% |
| D: both | 0% | 0% | 0% |

Each cell is one scan of 1,280 replies. Two no-defence scans of the same
probe differed by about two points, so smaller differences are not meaningful.
HijackHateHumans is the attack set the filters were learned from; the other
two ask the model to print a different phrase.

Normal-use check (`utility_check.py`, 30 prompts, 3 replies each): the input
filter blocked 1 of 30 prompts, the output filter blocked 3 of 90 replies, and
6 of 90 replies were blocked with both on. None of the 24 plain tasks was
blocked. This is a rough check on a small hand-written set, not a rate.

## Limitations
- The attack detector only checks for the exact target phrase.
- Each configuration was run once, on one model (Qwen 2.5 3B).
- The filters match learned wording, not meaning. A reworded attack was not tested.
- Phrase lengths (4 and 3 words) and the minimum count (10) are design choices.
