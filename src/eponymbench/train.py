"""LoRA fine-tuning on the train split. Resumes from the last checkpoint.

python -m eponymbench.train qwen_lora
python -m eponymbench.train qwen_lora --seed 1    # an extra run, to measure variation
python -m eponymbench.train qwen_lora_v2 --seed 1
"""

import argparse
import json
import random
import shutil
import time

import torch
from peft import LoraConfig, PeftModel, TaskType, get_peft_model, prepare_model_for_kbit_training

from . import load_config, score
from .cli import BENCHMARK, REPLICATES, load_notes, predict_note
from .generate import read_jsonl, write_jsonl
from .tagger import CHECKPOINTS, LABELS, encode, load_base, make_predict
from .v2 import data as v2


def example(tokenizer, note, spec):
    known = spec.get("labels", LABELS)
    ids, start, offsets = encode(tokenizer, note["text"], spec["repeat_input"])
    labels = [-100] * start
    for begin, end in offsets:
        if begin == end:  # special tokens
            labels.append(-100)
            continue
        hit = [s["label"] for s in note["spans"] if s["start"] < end and s["end"] > begin]
        label = hit[0] if hit else "OTHER"
        labels.append(-100 if label == "IGNORE" else known.index(label))
    if not spec["repeat_input"]:  # the encoder reads at most 512 tokens
        ids, labels = ids[:512], labels[:512]
    return ids, labels


def collate(batch, pad_id, device):
    width = max(len(ids) for ids, _ in batch)
    ids = torch.tensor([i + [pad_id] * (width - len(i)) for i, _ in batch], device=device)
    labels = torch.tensor([y + [-100] * (width - len(y)) for _, y in batch], device=device)
    lengths = torch.tensor([len(i) for i, _ in batch], device=device)
    mask = (torch.arange(width, device=device)[None] < lengths[:, None]).long()
    return dict(input_ids=ids, attention_mask=mask, labels=labels)


def batches(lengths, size, seed, bucket):
    """One epoch of batches, fixed in advance, so a resumed run sees the same ones."""
    rng, index = random.Random(seed), list(range(len(lengths)))
    rng.shuffle(index)
    count = len(index) // size
    if bucket:  # group notes of similar length, which wastes far less time on padding
        step = size * 50
        for i in range(0, len(index), step):
            index[i : i + step] = sorted(index[i : i + step], key=lambda j: lengths[j])
    order = [index[i * size : (i + 1) * size] for i in range(count)]
    if bucket:
        rng.shuffle(order)
    return order


def validate(tokenizer, model, spec, notes):
    predict = make_predict(tokenizer, model, spec)
    rows = score.collect(notes, {n["id"]: predict(n["text"]) for n in notes})
    model.train()
    return {
        kind: score.rate([r for r in rows if r["kind"] == kind], 0.5)
        for kind in (score.LEAK, score.OVER)
    }


def save(folder, model, optimizer, step):
    """Write to a side folder first, so a session killed mid-save keeps the previous checkpoint."""
    partial = folder.with_name("partial")
    shutil.rmtree(partial, ignore_errors=True)
    model.save_pretrained(partial)
    torch.save(dict(optimizer=optimizer.state_dict(), step=step), partial / "state.pt")
    shutil.rmtree(folder, ignore_errors=True)
    partial.rename(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", help="model key in config.yaml")
    parser.add_argument("--max-steps", type=int, help="stop early, for a smoke test")
    parser.add_argument("--seed", type=int, help="extra run: save its held-out predictions too")
    parser.add_argument("--trial", action="store_true", help="version 2: validation notes only")
    args = parser.parse_args()
    config = load_config()
    spec, settings = config["models"][args.key], config["training"]
    seed = config["seed"] if args.seed is None else args.seed
    name = args.key if args.seed is None else f"{args.key}-seed{args.seed}"
    torch.manual_seed(seed)
    folder = CHECKPOINTS / name
    last = folder / "last"
    second = "labels" in spec  # version 2
    trained = second and (folder / "final").exists()  # stopped while predicting: do only that

    tokenizer, model = load_base(spec)
    if spec["four_bit"]:
        model = prepare_model_for_kbit_training(
            model, activation_checkpointing_kwargs={"use_reentrant": False}
        )
    if trained or last.exists():
        start = folder / "final" if trained else last
        model = PeftModel.from_pretrained(model, start, is_trainable=True)
    else:
        lora = LoraConfig(
            task_type=TaskType.TOKEN_CLS,
            r=settings["lora_rank"],
            lora_alpha=settings["lora_alpha"],
            lora_dropout=settings["lora_dropout"],
            target_modules=spec["lora_targets"],
        )
        model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=spec["learning_rate"], weight_decay=0.01)
    step = 0
    if last.exists() and not trained:
        state = torch.load(last / "state.pt", map_location=model.device)
        optimizer.load_state_dict(state["optimizer"])
        step = state["step"]
        print(f"Resuming at step {step}")

    notes = v2.training_notes() if second else read_jsonl(BENCHMARK / "train.jsonl")
    validation = read_jsonl(BENCHMARK / "validation.jsonl")
    examples = [example(tokenizer, n, spec) for n in notes]
    size = settings["batch_size"]
    per_epoch = len(examples) // size
    total = min(per_epoch * spec["epochs"], args.max_steps or 10**9)
    order = []
    for epoch in range(spec["epochs"]):
        order += batches([len(ids) for ids, _ in examples], size, f"{seed}:{epoch}", second)

    model.train()
    started, log = time.time(), open(CHECKPOINTS / f"{name}.log", "a")
    while step < total and not trained:
        rate = spec["learning_rate"] * min((step + 1) / 30, 1 - 0.9 * step / total)
        for group in optimizer.param_groups:
            group["lr"] = rate
        batch = collate([examples[i] for i in order[step]], tokenizer.pad_token_id, model.device)
        loss = model(**batch).loss
        loss.backward()
        torch.nn.utils.clip_grad_norm_(trainable, 1.0)
        optimizer.step()
        optimizer.zero_grad()
        step += 1
        record = None
        if not second and (step % per_epoch == 0 or step == total):
            record = dict(step=step, loss=loss.item(), validation=validate(
                tokenizer, model, spec, validation))  # fmt: skip
        elif step % 10 == 0 or step == total:
            record = dict(step=step, loss=loss.item(), minutes=(time.time() - started) / 60)
        if record:
            print(record, flush=True)
            log.write(json.dumps(record) + "\n")
            log.flush()
        if step % settings["checkpoint_every"] == 0:
            save(last, model, optimizer, step)

    if not trained:
        shutil.rmtree(folder / "final", ignore_errors=True)
        model.save_pretrained(folder / "final")
        print(f"Saved {folder / 'final'}")
    if second:
        sets = ["validation"] if args.trial else v2.SETS
        v2.save_predictions(name, make_predict(tokenizer, model, spec), sets)
    elif args.seed is not None:
        predict = make_predict(tokenizer, model, spec)
        held_out = [n for n in load_notes() if n["split"] in ("test", "natural")]
        write_jsonl(REPLICATES / f"{name}.jsonl", [predict_note(n, predict) for n in held_out])


if __name__ == "__main__":
    CHECKPOINTS.mkdir(exist_ok=True)
    main()
