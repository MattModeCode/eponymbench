#!/bin/sh
# Rebuild everything from nothing: dataset, predictions for every system, reports.
set -e
uv run eponymbench generate
uv run hf download MattModeCode/eponymbench-adapters --include '*/final/*' --local-dir checkpoints
for system in presidio presidio_lexicon stanford stanford_lexicon roberta_i2b2 privacy_filter \
    encoder_lora qwen_lora qwen_zero_shot; do
    uv run eponymbench run --system "$system" --fresh
done
uv run eponymbench score
