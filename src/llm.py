"""Wrapper for LLM calls; pluggable to OpenAI or others."""

import os
import logging

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def generate_proposal(prompt: str) -> str:
    # stub. In a real system you'd call OpenAI, Anthropic, etc.
    logging.debug(f"LLM prompt: {prompt}")
    return f"[LLM generated proposal based on prompt]\n{prompt}"
