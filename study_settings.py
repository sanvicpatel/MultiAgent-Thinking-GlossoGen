"""Pinned settings shared by local and remote execution."""
SETTINGS = {
    "glossogen_commit": "1eac4fa51f65eb42ac7d5d1ffb0d199d6574e803",
    "model": "Qwen/Qwen3.8-27B",
    "model_revision": "37561816e66b5b9153b1b64c10968c18c1e6f4a0",
    "vllm_version": "0.31.0",
    "gpu": "H100:2",
    "context_length": 262144,
    "max_output_tokens": 16384,
    # The only DeepSeek models Sail serves are V4.1-Flash-1017 and V4-Flash-0731;
    # there is no Pro tier. Confirm with GET /v1/models before changing this.
    "judge_model": "deepseek-ai/DeepSeek-V4.1-Flash-1017",
    "judge_base_url": "https://api.sailresearch.com/v1",
    # True so baselines and the planned pre-game/reflection ablations share one
    # history policy; the paper does not specify this either way.
    "preserve_thinking": True,
}
