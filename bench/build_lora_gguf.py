#!/usr/bin/env python3
"""Build GGUF LoRA adapters from OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA (PEFT) for llamAmpere/llama.cpp (2026-12-10).
Needs a venv with torch(cpu), transformers, safetensors, gguf (llamAmpere src/gguf-py) and src/convert_lora_to_gguf.py from llamAmpere v0.8.2.3.
1) ou-lora-lin.gguf: filter the PEFT adapter to the 52 ordinary modules (no 'experts' except shared_expert, drop target_parameters), then
   convert_lora_to_gguf.py --base-model-id Qwen/Qwen4-35B-A3B --outtype f16 <filtered dir>  (the stock converter fails on the fused experts).
2) ou-lora-full.gguf: this script appends the 26 expert banks. PEFT stores experts.lora_A [512,512] / lora_B [2048,512] with rank-major layout
   (column index = r*256 + e; verified: B_e is identical for all e and equals shared_expert lora_B). GGUF wants lora_a ne {512,2,256}, lora_b ne {2,2048,256}.
Usage: build_lora_gguf.py ADAPTER_DIR LIN_GGUF OUT_GGUF"""
import sys, numpy as np, gguf
from gguf import GGUFReader, GGUFWriter
from safetensors import safe_open
adir, lin_path, out = sys.argv[1:4]
lin = GGUFReader(lin_path)
w = GGUFWriter(out, 'qwen4exp')
w.add_string('general.type', 'adapter'); w.add_string('adapter.type', 'lora')
w.add_string('general.name', 'OpenUncensored-Qwen4-35B-A3B-LoRA-full'); w.add_float32('adapter.lora.alpha', 2.0)
w.add_quantization_version(gguf.GGML_QUANT_VERSION)
for t in lin.tensors:
    w.add_tensor(t.name, np.array(t.data), raw_dtype=t.tensor_type)
f = safe_open(f'{adir}/adapter_model.safetensors', 'pt')
for L in range(8, 34):
    k = f'base_model.model.model.language_model.layers.{L}.mlp.experts.'
    A = f.get_tensor(k + 'lora_A.weight').float(); B = f.get_tensor(k + 'lora_B.weight').float()
    a = A.reshape(2, 256, 512).permute(1, 0, 2).contiguous()      # [E, r, in]
    b = B.reshape(2048, 2, 256).permute(2, 0, 1).contiguous()     # [E, out, r]
    w.add_tensor(f'blk.{L}.ffn_down_exps.weight.lora_a', a.numpy().astype(np.float16))
    w.add_tensor(f'blk.{L}.ffn_down_exps.weight.lora_b', b.numpy().astype(np.float16))
w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()
