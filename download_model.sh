#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p models
base=https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/resolve/e8f8c211226b894fcb81acc59f3b34ba3efd5f42
fetch(){
    file=models/${1##*/}
    if echo "$2  $file" | sha256sum --check --status 2>/dev/null; then return; fi
    curl --retry 2 -fsSL "$base/$1" -o "$file.part"
    echo "$2  $file.part" | sha256sum -c -
    mv "$file.part" "$file"
}
fetch tokenizer.json 2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8
fetch onnx/model_quint8_avx2.onnx 98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f
