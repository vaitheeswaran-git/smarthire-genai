# SmartHire GenAI — project report

## Design

The portal uses a modular pipeline: document extraction, profile parsing, role retrieval, CV suggestions, and a career mentor. The local fallback keeps the demonstration usable without credentials. With an OpenAI key, structured extraction and generation become available; the mentor receives only retrieved local snippets and is instructed to cite them and abstain when unsupported.

## Current scope

The included job corpus is synthetic and small. Resume extraction without an LLM detects a limited skill list and may miss layout-specific information. TF-IDF is used for semantic-like retrieval in the zero-setup fallback; this is not equivalent to a trained embedding model. FAISS and sentence-transformers are listed as optional extensions for a larger corpus.

## Evaluation results

Not yet measured. Fill in `answer_quality.md` after running the evaluation prompts. Do not treat similarity scores as hiring decisions.

## Next steps

Add a curated licensed dataset, compare embedding models on a labeled query set, improve PDF OCR for scanned documents, and review privacy, bias, and answer quality before any real deployment.
