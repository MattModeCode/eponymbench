#!/bin/sh
# Ten runs of both version 2 models. Finished runs are skipped and a stopped run resumes.
set -e
for seed in 1 2 3 4 5 6 7 8 9 10; do
    for key in encoder_lora_v2 qwen_lora_v2; do
        [ -f "predictions/v2/$key-seed$seed/version1.jsonl" ] && continue
        uv run python -m eponymbench.train "$key" --seed "$seed"
    done
done
