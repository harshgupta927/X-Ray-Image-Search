"""
Models package for X-ray image search
"""

import os
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("FORCE_TF_AVAILABLE", "0")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

from .text_embeddings import TextEmbeddingEngine
from .image_embeddings import ImageEmbeddingEngine

__all__ = ['TextEmbeddingEngine', 'ImageEmbeddingEngine']
