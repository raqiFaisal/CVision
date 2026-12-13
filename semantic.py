"""Local multilingual MiniLM inference with masked mean pooling."""
from pathlib import Path
from functools import lru_cache
from threading import Lock
import numpy as np

inference_lock = Lock()

@lru_cache(maxsize=1)
def load_model(folder):
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128, stride=16)
    tokenizer.no_padding()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(str(folder / "model_quint8_avx2.onnx"), options,
                                   providers=["CPUExecutionProvider"])
    return tokenizer, session

def embed(text, tokenizer, session):
    first = tokenizer.encode(text)
    chunks = [first, *first.overflowing]
    vectors = []
    for start in range(0,len(chunks),8):
        batch = chunks[start:start+8]
        width = max(len(chunk.ids) for chunk in batch)
        ids = np.ones((len(batch),width),dtype=np.int64)
        mask = np.zeros_like(ids)
        for i, chunk in enumerate(batch):
            ids[i,:len(chunk.ids)] = chunk.ids
            mask[i,:len(chunk.ids)] = 1
        vectors.append(pooled_vectors(session,ids,mask))
    return np.vstack(vectors)

def semantic_similarity(cv, job, folder):
    """Average each job chunk's highest cosine with a resume chunk."""
    folder = Path(folder)
    if not all((folder / name).is_file() for name in ("tokenizer.json","model_quint8_avx2.onnx")):
        return None
    with inference_lock:
        tokenizer, session = load_model(folder)
        resume = embed(cv,tokenizer,session)
        role = embed(job,tokenizer,session)
    return round(float((role @ resume.T).max(axis=1).mean().clip(-1,1)),3)

def highlight(cv, job, folder):
    """Select an existing detail to improve, never generate a claimed achievement."""
    import re
    lines = [s.strip()[:280] for s in cv.splitlines()
             if len(s.strip()) >= 20 and "@" not in s and not re.search(r"\d{7}",s)][:16]
    if not lines:
        return None
    with inference_lock:
        tokenizer, session = load_model(Path(folder))
        role = embed(job,tokenizer,session)
        # One window per candidate, scored against all parts of the job.
        ids = [tokenizer.encode(line).ids for line in lines]
        width = max(map(len,ids))
        inputs = np.ones((len(lines),width),dtype=np.int64)
        mask = np.zeros_like(inputs)
        for i,tokens in enumerate(ids):
            inputs[i,:len(tokens)] = tokens
            mask[i,:len(tokens)] = 1
        vectors = pooled_vectors(session, inputs, mask)
        return lines[int((vectors @ role.T).mean(axis=1).argmax())]

def pooled_vectors(session, ids, mask):
    hidden = session.run(None,dict(input_ids=ids,attention_mask=mask,
                                   token_type_ids=np.zeros_like(ids)))[0]
    pooled = (hidden * mask[:,:,None]).sum(axis=1) / mask.sum(axis=1,keepdims=True)
    return (pooled / np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-9))
