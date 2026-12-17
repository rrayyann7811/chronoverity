# Retrieval validation

40 queries. Recall averages the fraction of gold documents found per query. MRR uses the first kept gold document. The last column counts gold documents incorrectly set aside across queries.

| Configuration | Recall@1 | Recall@5 | MRR | Wrongly set aside |
|---|---:|---:|---:|---:|
| BM25 | 0.8750 | 0.9750 | 0.9294 | 0 |
| Dense | 0.9250 | 1.0000 | 0.9750 | 0 |
| RRF | 0.9250 | 1.0000 | 0.9750 | 0 |
| RRF + reranker | 0.9250 | 1.0000 | 0.9708 | 0 |
