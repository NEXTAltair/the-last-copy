#!/bin/sh
set -eu
repo=Xenova/clip-vit-base-patch32
mkdir -p models/$repo/onnx
for f in config.json tokenizer.json tokenizer_config.json preprocessor_config.json onnx/model_quantized.onnx;do
 curl -fsSL --retry 2 "https://huggingface.co/$repo/resolve/main/$f" -o "models/$repo/$f"
done
