"""Allowlist for public GitHub release-note collection and evidence links."""
import re

LEGACY_REPOSITORIES = {
    'pytorch': 'pytorch/pytorch',
    'vllm': 'vllm-project/vllm',
    'diffusers': 'huggingface/diffusers',
    'onnxruntime': 'microsoft/onnxruntime',
    'anthropic-sdk-python': 'anthropics/anthropic-sdk-python',
    'openai-python': 'openai/openai-python',
    'transformers': 'huggingface/transformers',
}
REPOSITORIES = {
    **LEGACY_REPOSITORIES,
    'ollama': 'ollama/ollama',
    'mlx': 'ml-explore/mlx',
    'mlx-lm': 'ml-explore/mlx-lm',
    'llama-cpp': 'ggml-org/llama.cpp',
    'sglang': 'sgl-project/sglang',
    'google-adk-python': 'google/adk-python',
    'google-genai-python': 'googleapis/python-genai',
    'openai-agents-python': 'openai/openai-agents-python',
    'pydantic-ai': 'pydantic/pydantic-ai',
    'huggingface-hub': 'huggingface/huggingface_hub',
    'smolagents': 'huggingface/smolagents',
    'qdrant': 'qdrant/qdrant',
    'chroma': 'chroma-core/chroma',
    'tensorrt-llm': 'NVIDIA/TensorRT-LLM',
    'onnxruntime-genai': 'microsoft/onnxruntime-genai',
    'claude-code': 'anthropics/claude-code',
    'deepgemm': 'deepseek-ai/DeepGEMM',
    'grok-typescript-sdk': 'xai-org/xai-sdk-ts',
}
PROJECTS_BY_REPOSITORY = {repo: project for project, repo in REPOSITORIES.items()}
PRIORITY_COMPANIES = frozenset({'anthropics', 'deepseek-ai', 'openai', 'nvidia', 'xai-org'})
VERSION_TAG = re.compile(r'v?[0-9]+(?:\.[0-9]+){1,3}')
LLAMA_BUILD_TAG = re.compile(r'b[0-9]{4,8}')
DEEPGEMM_TAG = re.compile(r'v?[0-9]+(?:\.[0-9]+){1,3}(?:\.post[0-9]+)?')
PROJECT_TAGS = {'llama-cpp':LLAMA_BUILD_TAG, 'deepgemm':DEEPGEMM_TAG}


def valid_release_tag(project, tag):
    if not isinstance(tag, str):
        return False
    pattern = PROJECT_TAGS.get(project, VERSION_TAG)
    return bool(pattern.fullmatch(tag))
