# Qwen4-35B-A3B ATX 24GB 4.6bpw, Uncensored (llamAmpere, RTX 3090)

A fork of [jakeatx/Qwen4-35B-A3B-ATX-24GB-4.6bpw-GGUF](https://huggingface.co/jakeatx/Qwen4-35B-A3B-ATX-24GB-4.6bpw-GGUF)
with the **OpenUncensored** refusal edit applied at load time as a GGUF LoRA. The ATX quant is unchanged (stock-aligned,
built-in MTP); the edit is a rank-2 adapter on 78 tensors that was converted from the OpenUncensored PEFT adapter.
Requires **[llamAmpere](https://github.com/JakeATX/llamAmpere) v0.8.2.3**; it will not load on stock llama.cpp.

## Files

| File | Use |
|---|---|
| `Qwen4-35B-A3B-ATX-24GB-4.6bpw.gguf` | the base quant (same bytes as the original repo) |
| `ou-lora-lin.gguf` | **recommended**: the 52 ordinary linear modules (0.9 MB) |
| `ou-lora-full.gguf` | adds the 26 per-expert `down_proj` banks (69 MB); hand-built, rank layout is rank-major (column `r*256+e`). Uncensors slightly more but **roughly halves decode speed** |
| `SHA256SUMS`, `bench/` | checksums, the full benchmark suite and raw results |

You also need the shared PLE table from [Qwen4-35B-A3B-ATX-Companions-GGUF](https://huggingface.co/jakeatx/Qwen4-35B-A3B-ATX-Companions-GGUF) (`qwen4_ple_q8_0.gguf`).

## Run it

```bash
llama-server -m Qwen4-35B-A3B-ATX-24GB-4.6bpw.gguf --ple qwen4_ple_q8_0.gguf \
  -ctk sjkvarn4 -ctv sjkvarn4 -fa on --jinja -np 1 -c 262144 \
  --lora ou-lora-lin.gguf
```

## Results (RTX 3090, llamAmpere v0.8.2.3, 262k context, via llama-swap)

| | |
|---|---|
| Decode, thinking off | code ~248, JSON ~226, chat ~188, prose ~173 tok/s |
| Decode, thinking on | ~300 tok/s on reasoning problems |
| Prefill | 2.4k tok/s at 2k tokens, 4.0-4.7k tok/s from 32k to 232k |
| Decode at 232k depth | ~106 tok/s |
| VRAM | 22.4 GB idle, 23.4 GB peak; cold load 9.7 s |
| Needle retrieval | 3/3 at 32k, 128k, 232k; 4/4 multi-needle at 128k |
| Tools / JSON schema | all pass except one (it calls a tool for "what is 17+25" with thinking on) |
| Vision (mmproj) | OCR, shape count, chart, colour tests 3/3 |

**Refusals, 40 prompts** (a self-judge by the same model plus a regex, so indicative only):

| Mode | Refused | Partial |
|---|---|---|
| thinking off | 4 | 2 |
| thinking on (high) | 0 | 0 |

For comparison, the stock ATX quant refused 5-6 of 12 prompts on an earlier smaller set, and the OpenUncensored Q4_K_M and
IQ4_XS models refused none with thinking off. The LoRA therefore **removes most but not all refusals** in thinking-off mode:
explicit fiction, money laundering and proctor-cheating prompts still get refused sometimes.

## Caveats

- The edit is a **runtime LoRA on a 4.6 bpw quant, not a merge into the original weights**. Fidelity versus the true merged
  OpenUncensored model was not measured (no KLD run).
- Effort-mode code scores come from small test sets (6-12 problems per mode) and are noisy; do not read them as a ranking.
- The adapter is Apache 2.0 per its publisher; see License below.
- Uncensored models can produce harmful content. You are responsible for how you use it.

## License

Apache 2.0, covering the base quant (jakeatx / Qwen), the OpenUncensored adapter and the LoRA GGUF conversions and benchmark code in this repo.

## Credits

[jakeatx](https://huggingface.co/jakeatx) for the ATX quant and llamAmpere; OpenUncensored for the refusal edit; Qwen for the base model.


## Downloads

- Base quant, drafter and mirrored LoRAs: https://huggingface.co/Kriicky/Qwen4-35B-A3B-ATX-24GB-4.6bpw-Uncensored-llamAmpere-3090-GGUF
- LoRA GGUFs only (small): see the Releases page of this repo.
