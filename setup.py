"""
Setup Script
Orchestrates the complete setup process for X-ray image search system
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from data_loader import XRayDataLoader
from models.text_embeddings import TextEmbeddingEngine
from models.image_embeddings import ImageEmbeddingEngine


def main():
    """
    Complete setup process
    """
    print("\n" + "="*80)
    print(" X-RAY IMAGE SEARCH - COMPLETE SETUP")
    print("="*80 + "\n")
    
    # Step 1: Download datasets
    print("STEP 1: Downloading datasets from Kaggle")
    print("-" * 80)
    loader = XRayDataLoader()
    
    if not loader.metadata_path.exists():
        total_images = loader.download_datasets()
        print(f"\n✓ Downloaded {total_images} images")
    else:
        print("✓ Data already exists. Skipping download.")
        df = loader.load_metadata()
        print(f"✓ Found {len(df)} images")
    
    # Step 2: Generate text embeddings
    print("\n" + "="*80)
    print("STEP 2: Generating text embeddings")
    print("-" * 80)
    text_engine = TextEmbeddingEngine()
    text_engine.generate_embeddings()
    stats = text_engine.get_statistics()
    if stats:
        print(f"✓ Text embeddings ready: {stats['num_images']} images, {stats['embedding_dim']}D")
    else:
        print("✓ Text embeddings ready")
    
    # Step 3: Generate image embeddings
    print("\n" + "="*80)
    print("STEP 3: Generating image embeddings")
    print("-" * 80)
    
    # Try CLIP first
    try:
        import clip  # type: ignore
        model_type = 'clip'
    except ImportError:
        print("⚠️  CLIP not available, using ResNet50")
        model_type = 'resnet50'
    
    image_engine = ImageEmbeddingEngine(model_type=model_type)
    image_engine.generate_embeddings()
    stats = image_engine.get_statistics()
    if stats:
        print(f"✓ Image embeddings ready: {stats['num_images']} images, {stats['embedding_dim']}D")
    else:
        print("✓ Image embeddings ready")
    
    # Step 4: Test search
    print("\n" + "="*80)
    print("STEP 4: Testing search functionality")
    print("-" * 80)
    
    test_query = "fractured bone x-ray"
    print(f"Test query: '{test_query}'")
    results = text_engine.search(test_query, top_k=3)
    print("Top 3 results:")
    for i, (idx, row) in enumerate(results.iterrows(), 1):
        print(f"  {i}. {row['image_name']} ({row['category']}) - Score: {row['similarity']:.4f}")
    
    # Complete
    print("\n" + "="*80)
    print(" SETUP COMPLETE!")
    print("="*80)
    print("\n✓ All components ready")
    print("\n🚀 To start the application, run:")
    print("   streamlit run app.py")
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()
