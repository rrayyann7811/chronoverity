# M3.1 reranker comparison

MiniLM remains the default. BGE improved MRR and Recall@1. Its full model run exceeded the 1.5 GB limit and its relevance balanced accuracy was slightly lower.

| Reranker on MPS | MRR | Recall@1 | Relevance balanced accuracy | Retrieval peak GB | Full peak GB |
|---|---:|---:|---:|---:|---:|
| cross-encoder/ms-marco-MiniLM-L-6-v2 (fp32) | 0.9708 | 0.9250 | 0.972167 | 1.155 | 1.322 |
| BAAI/bge-reranker-base (fp16) | 0.9875 | 0.9500 | 0.967401 | 1.492 | 2.388 |

Each run set RERANKER_MODEL, ran `make calibrate` and then `make retrieval-check` in a fresh process with that model's fitted coefficients. BGE used fp16 on MPS, verified at load time. MiniLM used batches of eight and BGE used four. The embedding model, index, queries and first-stage settings were shared.

Retrieval metrics cover 40 validation queries with gold documents, including eight insufficient queries. Both models achieved Recall@5 of 1.0000 and zero incorrectly excluded gold documents. Relevance balanced accuracy is in-sample on 1,040 labeled query–chunk pairs at each model's best threshold (MiniLM 0.093732, BGE 0.397735).

Memory is the peak sampled MPS driver allocation in decimal GB at 10 ms intervals, including cached allocations. Full calibration exercises embedding, reranking, QA and NLI. The retrieval-only run omits QA and NLI. Sampling may miss shorter spikes. These figures exclude host memory outside the MPS driver.
