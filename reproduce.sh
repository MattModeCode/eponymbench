#!/bin/sh
# Rebuild everything from nothing: dataset, predictions for every system, reports.
# The fine-tuned systems need their weights; see "Fine-tuned weights" in the README.
set -e
uv run eponymbench generate
for system in presidio presidio_lexicon stanford stanford_lexicon roberta_i2b2 privacy_filter \
    encoder_lora qwen_lora; do
    uv run eponymbench run --system "$system" --fresh
done
uv run eponymbench score
