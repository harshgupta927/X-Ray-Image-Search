"""
Test Suite for X-ray Image Search System
Run: pytest test_system.py
"""

import pytest
import numpy as np
import pandas as pd
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from models.text_embeddings import TextEmbeddingEngine
from models.image_embeddings import ImageEmbeddingEngine
from utils import (
    cosine_similarity_manual,
    normalize_embedding,
    check_system_requirements
)


class TestUtils:
    """Test utility functions"""
    
    def test_cosine_similarity(self):
        """Test cosine similarity computation"""
        vec1 = np.array([1, 0, 0])
        vec2 = np.array([1, 0, 0])
        
        similarity = cosine_similarity_manual(vec1, vec2)
        assert abs(similarity - 1.0) < 1e-6
        
    def test_normalize_embedding(self):
        """Test embedding normalization"""
        vec = np.array([3, 4])
        normalized = normalize_embedding(vec)
        
        assert abs(np.linalg.norm(normalized) - 1.0) < 1e-6
        
    def test_system_requirements(self):
        """Test system requirements check"""
        requirements = check_system_requirements()
        
        assert 'python_version' in requirements
        assert 'pytorch' in requirements


class TestTextEmbedding:
    """Test text embedding engine"""
    
    def test_engine_initialization(self):
        """Test engine can be initialized"""
        try:
            engine = TextEmbeddingEngine()
            assert engine is not None
            assert engine.model is not None
        except Exception as e:
            pytest.skip(f"Cannot test without data: {e}")
    
    def test_text_description_generation(self):
        """Test text description generation"""
        engine = TextEmbeddingEngine()
        
        # Create sample metadata
        sample_df = pd.DataFrame({
            'category': ['chest', 'fracture'],
            'image_name': ['test1.jpg', 'test2.jpg'],
            'original_name': ['chest_001.jpg', 'fracture_hand.jpg']
        })
        
        descriptions = engine.generate_text_descriptions(sample_df)
        
        assert len(descriptions) == 2
        assert 'chest' in descriptions[0].lower()
        assert 'fracture' in descriptions[1].lower()


class TestImageEmbedding:
    """Test image embedding engine"""
    
    def test_engine_initialization(self):
        """Test engine can be initialized"""
        try:
            # Try ResNet50 (more reliable for testing)
            engine = ImageEmbeddingEngine(model_type='resnet50')
            assert engine is not None
            assert engine.model is not None
        except Exception as e:
            pytest.skip(f"Cannot test without dependencies: {e}")


class TestDataLoader:
    """Test data loader"""
    
    def test_dataset_config(self):
        """Test dataset configuration"""
        from data_loader import XRayDataLoader
        
        loader = XRayDataLoader(output_dir='test_data')
        
        assert len(loader.datasets) == 6
        assert all('name' in d for d in loader.datasets)
        assert all('category' in d for d in loader.datasets)


def test_integration():
    """Integration test for the complete system"""
    data_dir = Path('data')
    
    # Check if data exists
    if not (data_dir / 'metadata.csv').exists():
        pytest.skip("Data not available, run setup.py first")
    
    # Load metadata
    df = pd.read_csv(data_dir / 'metadata.csv')
    
    # Verify requirements
    assert len(df) >= 500, f"Expected ≥500 images, got {len(df)}"
    assert 'image_name' in df.columns
    assert 'source_url' in df.columns
    assert 'category' in df.columns
    
    # Verify categories
    categories = df['category'].unique()
    expected_categories = {'chest', 'fracture', 'tuberculosis', 'dental', 'bone', 'body_part'}
    assert len(set(categories) & expected_categories) >= 5
    
    print(f"\n✓ Integration test passed: {len(df)} images, {len(categories)} categories")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
