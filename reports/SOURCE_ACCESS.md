# Official release source access

On December 24, 2026, the owner approved adding official release sources that
permit automated access. Access uses the public GitHub REST **List releases**
endpoint. The collector requests one page of up to eight records per repository,
serially, with conditional ETags for recurring requests. It uses public metadata
and release notes for private research, attribution, and original summaries.
It excludes contributor credits from story extraction and leaves assets and
linked pages outside collection.

- [GitHub API terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#h-api-terms)
- [Public List releases endpoint](https://docs.github.com/en/rest/releases/releases#list-releases)
- [REST API rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)
- [REST API request and conditional request guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api)

The original sources are PyTorch, vLLM, Diffusers, ONNX Runtime, Anthropic
Python SDK, OpenAI Python SDK, and Transformers.

| Additional source | Official release page |
| --- | --- |
| Ollama | [ollama/ollama](https://github.com/ollama/ollama/releases) |
| MLX | [ml-explore/mlx](https://github.com/ml-explore/mlx/releases) |
| MLX LM | [ml-explore/mlx-lm](https://github.com/ml-explore/mlx-lm/releases) |
| llama.cpp | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp/releases) |
| SGLang | [sgl-project/sglang](https://github.com/sgl-project/sglang/releases) |
| Google Agent Development Kit | [google/adk-python](https://github.com/google/adk-python/releases) |
| Google Gen AI Python SDK | [googleapis/python-genai](https://github.com/googleapis/python-genai/releases) |
| OpenAI Agents SDK | [openai/openai-agents-python](https://github.com/openai/openai-agents-python/releases) |
| Pydantic AI | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai/releases) |
| Hugging Face Hub | [huggingface/huggingface_hub](https://github.com/huggingface/huggingface_hub/releases) |
| smolagents | [huggingface/smolagents](https://github.com/huggingface/smolagents/releases) |
| Qdrant | [qdrant/qdrant](https://github.com/qdrant/qdrant/releases) |
| Chroma | [chroma-core/chroma](https://github.com/chroma-core/chroma/releases) |
| TensorRT-LLM | [NVIDIA/TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM/releases) |
| ONNX Runtime GenAI | [microsoft/onnxruntime-genai](https://github.com/microsoft/onnxruntime-genai/releases) |
| Claude Code | [anthropics/claude-code](https://github.com/anthropics/claude-code/releases) |
| DeepSeek DeepGEMM | [deepseek-ai/DeepGEMM](https://github.com/deepseek-ai/DeepGEMM/releases) |
| Grok TypeScript SDK | [xai-org/xai-sdk-ts](https://github.com/xai-org/xai-sdk-ts/releases) |

The collector uses the repository allowlist in `newsletter/release_sources.py`.
Its release URLs and tags are checked again when building an evidence ledger or
recording publication history. Source review and editorial review stay explicit.

The live ranking gives a modest preference to qualifying releases from
Anthropic, DeepSeek, OpenAI, NVIDIA, and xAI. It continues to check freshness,
release stability, significance, and duplicate or published coverage. The
[ChatGPT product release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)
are an official editorial reference. The automated GitHub collector currently
covers OpenAI releases through its SDK feeds.
