"""
Utility functions for X-ray image search system
"""

import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import pandas as pd


def cosine_similarity_manual(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Compute cosine similarity between two vectors
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Cosine similarity score [-1, 1]
    """
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)


def normalize_embedding(embedding: np.ndarray) -> np.ndarray:
    """
    Normalize embedding to unit length
    
    Args:
        embedding: Input embedding vector
        
    Returns:
        Normalized embedding
    """
    norm = np.linalg.norm(embedding)
    if norm == 0:
        return embedding
    return embedding / norm


def validate_image_path(image_path: Path) -> bool:
    """
    Validate that image path exists and is a valid image file
    
    Args:
        image_path: Path to image file
        
    Returns:
        True if valid, False otherwise
    """
    if not image_path.exists():
        return False
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
    return image_path.suffix.lower() in valid_extensions


def format_similarity_score(score: float) -> str:
    """
    Format similarity score for display
    
    Args:
        score: Similarity score
        
    Returns:
        Formatted string
    """
    percentage = score * 100
    return f"{percentage:.2f}%"


def create_metadata_summary(metadata_df: pd.DataFrame) -> Dict:
    """
    Create summary statistics from metadata
    
    Args:
        metadata_df: Metadata DataFrame
        
    Returns:
        Dictionary with summary statistics
    """
    return {
        'total_images': len(metadata_df),
        'categories': metadata_df['category'].unique().tolist(),
        'category_counts': metadata_df['category'].value_counts().to_dict(),
        'sources': metadata_df['source_url'].unique().tolist()
    }


def batch_process(items: List, batch_size: int):
    """
    Generator for batch processing
    
    Args:
        items: List of items to process
        batch_size: Size of each batch
        
    Yields:
        Batches of items
    """
    for i in range(0, len(items), batch_size):
        yield items[i:i + batch_size]


def get_top_k_indices(similarities: np.ndarray, k: int) -> np.ndarray:
    """
    Get indices of top K similar items
    
    Args:
        similarities: Array of similarity scores
        k: Number of top items to return
        
    Returns:
        Array of indices
    """
    return np.argsort(similarities)[-k:][::-1]


def check_system_requirements() -> Dict[str, bool]:
    """
    Check if all system requirements are met
    
    Returns:
        Dictionary with requirement checks
    """
    requirements = {}
    
    # Check Python version
    import sys
    requirements['python_version'] = sys.version_info >= (3, 8)
    
    # Check if PyTorch is available
    try:
        import torch
        requirements['pytorch'] = True
        requirements['cuda'] = torch.cuda.is_available()
    except ImportError:
        requirements['pytorch'] = False
        requirements['cuda'] = False
    
    # Check if CLIP is available
    try:
        import clip  # type: ignore
        requirements['clip'] = True
    except ImportError:
        requirements['clip'] = False
    
    # Check if Sentence-Transformers is available
    try:
        import sentence_transformers
        requirements['sentence_transformers'] = True
    except ImportError:
        requirements['sentence_transformers'] = False
    
    # Check data directory
    data_dir = Path('data')
    requirements['data_dir_exists'] = data_dir.exists()
    
    if data_dir.exists():
        requirements['metadata_exists'] = (data_dir / 'metadata.csv').exists()
        requirements['images_dir_exists'] = (data_dir / 'images').exists()
    else:
        requirements['metadata_exists'] = False
        requirements['images_dir_exists'] = False
    
    return requirements


def print_system_info():
    """
    Print system information and requirements check
    """
    print("\n" + "="*80)
    print(" SYSTEM REQUIREMENTS CHECK")
    print("="*80 + "\n")
    
    requirements = check_system_requirements()
    
    for req, status in requirements.items():
        status_icon = "✓" if status else "✗"
        print(f"{status_icon} {req.replace('_', ' ').title()}: {status}")
    
    print("\n" + "="*80 + "\n")
    
    if not all(requirements.values()):
        print("⚠️  Some requirements are missing. Please install:")
        print("   pip install -r requirements.txt")
    else:
        print("✓ All requirements met!")


if __name__ == "__main__":
    print_system_info()
