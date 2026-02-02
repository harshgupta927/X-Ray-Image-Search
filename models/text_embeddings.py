"""
Text Embedding Module
Generates and manages text embeddings for X-ray image search
Uses Sentence-Transformers for semantic text understanding
"""

import os
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("FORCE_TF_AVAILABLE", "0")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np
import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from tqdm import tqdm
import pickle


class TextEmbeddingEngine:
    """
    Handles text-based search using sentence embeddings
    """
    
    def __init__(self, model_name='all-MiniLM-L6-v2', data_dir='data'):
        """
        Initialize text embedding engine
        
        Args:
            model_name: Sentence-Transformer model name
            data_dir: Directory containing metadata.csv
        """
        self.model_name = model_name
        self.data_dir = Path(data_dir)
        self.metadata_path = self.data_dir / "metadata.csv"
        self.embeddings_path = self.data_dir / "text_embeddings.npy"
        self.model_path = self.data_dir / "text_model_info.pkl"
        
        print(f"Loading text embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print("✓ Model loaded successfully")
        
        self.metadata = None
        self.embeddings = None
        self.text_descriptions = None
        
    def generate_text_descriptions(self, metadata_df):
        """
        Generate searchable text descriptions from metadata
        
        Args:
            metadata_df: DataFrame with image metadata
            
        Returns:
            List of text descriptions
        """
        descriptions = []
        
        for _, row in metadata_df.iterrows():
            # Create rich text description for each image
            desc = f"{row['category']} x-ray image"
            
            # Add original filename context
            if 'original_name' in row:
                original = row['original_name'].lower().replace('_', ' ').replace('-', ' ')
                desc += f" {original}"
            
            # Add category-specific keywords
            category_keywords = {
                'chest': 'lung thorax chest cavity respiratory',
                'fracture': 'broken bone crack injury trauma',
                'tuberculosis': 'tb lung infection disease pulmonary',
                'dental': 'tooth teeth jaw oral mouth',
                'bone': 'skeletal osseous skeleton',
                'body_part': 'anatomy anatomical body region'
            }
            
            if row['category'] in category_keywords:
                desc += f" {category_keywords[row['category']]}"
            
            descriptions.append(desc)
        
        return descriptions
    
    def generate_embeddings(self, force_regenerate=False):
        """
        Generate embeddings for all images in metadata
        
        Args:
            force_regenerate: Force regeneration even if embeddings exist
        """
        # Load metadata
        if not self.metadata_path.exists():
            raise FileNotFoundError(f"Metadata not found: {self.metadata_path}")
        
        self.metadata = pd.read_csv(self.metadata_path)
        print(f"Loaded metadata: {len(self.metadata)} images")
        
        # Check if embeddings already exist
        if self.embeddings_path.exists() and not force_regenerate:
            print("Loading existing text embeddings...")
            self.embeddings = np.load(self.embeddings_path)
            with open(self.model_path, 'rb') as f:
                saved_info = pickle.load(f)
                self.text_descriptions = saved_info.get('descriptions', [])

            if self.embeddings.shape[0] != len(self.metadata) or len(self.text_descriptions) != len(self.metadata):
                print("Metadata size changed. Regenerating text embeddings...")
                self.embeddings = None
                self.text_descriptions = None
            else:
                print(f"✓ Loaded embeddings: {self.embeddings.shape}")
                return
        
        # Generate text descriptions
        print("Generating text descriptions...")
        self.text_descriptions = self.generate_text_descriptions(self.metadata)
        
        # Generate embeddings
        print("Generating text embeddings...")
        self.embeddings = self.model.encode(
            self.text_descriptions,
            show_progress_bar=True,
            batch_size=32,
            convert_to_numpy=True
        )
        
        # Save embeddings
        np.save(self.embeddings_path, self.embeddings)
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'descriptions': self.text_descriptions,
                'model_name': self.model_name
            }, f)
        
        embeddings_array = np.array([e.cpu().numpy() if hasattr(e, 'cpu') else e for e in self.embeddings]) if isinstance(self.embeddings, list) else self.embeddings
        print(f"✓ Embeddings saved: {embeddings_array.shape}")
        print(f"✓ Saved to: {self.embeddings_path}")
    
    def search(self, query, top_k=10, category_filter=None):
        """
        Search for images using text query
        
        Args:
            query: Search query string
            top_k: Number of results to return
            category_filter: Filter by category (optional)
            
        Returns:
            DataFrame with search results and similarity scores
        """
        if self.embeddings is None:
            raise ValueError("Embeddings not generated. Call generate_embeddings() first.")
        
        # Encode query
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # Compute similarities
        embeddings_array = np.array([e.cpu().numpy() if hasattr(e, 'cpu') else e for e in self.embeddings]) if isinstance(self.embeddings, list) else self.embeddings
        similarities = cosine_similarity(query_embedding, embeddings_array)[0]  # type: ignore
        
        # Create results DataFrame
        if self.metadata is None:
            raise ValueError("Metadata not loaded. Run generate_embeddings() first.")
        results_df = self.metadata.copy()
        results_df['similarity'] = similarities
        results_df['query'] = query
        
        # Apply category filter if specified
        if category_filter and category_filter != 'All':
            results_df = results_df[results_df['category'] == category_filter]
        
        # Sort by similarity
        results_df = results_df.sort_values('similarity', ascending=False)
        
        # Return top K results
        return results_df.head(top_k)
    
    def get_statistics(self):
        """
        Get statistics about the text embedding engine
        """
        if self.embeddings is None or self.metadata is None:
            return None
        
        embeddings_array = np.array([e.cpu().numpy() if hasattr(e, 'cpu') else e for e in self.embeddings]) if isinstance(self.embeddings, list) else self.embeddings
        return {
            'model_name': self.model_name,
            'num_images': len(self.metadata),
            'embedding_dim': embeddings_array.shape[1],
            'categories': self.metadata['category'].unique().tolist(),
            'category_counts': self.metadata['category'].value_counts().to_dict()
        }


def main():
    """
    Main execution for text embedding generation
    """
    print("\n" + "="*80)
    print(" TEXT EMBEDDING ENGINE")
    print("="*80 + "\n")
    
    # Initialize engine
    engine = TextEmbeddingEngine()
    
    # Generate embeddings
    engine.generate_embeddings()
    
    # Display statistics
    stats = engine.get_statistics()
    if stats:
        print("\n" + "="*80)
        print("ENGINE STATISTICS")
        print("="*80)
        print(f"Model: {stats['model_name']}")
        print(f"Total images: {stats['num_images']}")
        print(f"Embedding dimension: {stats['embedding_dim']}")
        print(f"\nCategory distribution:")
        for cat, count in stats['category_counts'].items():
            print(f"  {cat}: {count}")
    
    # Test search
    print("\n" + "="*80)
    print("TEST SEARCH")
    print("="*80)
    test_queries = [
        "fractured hand bone x-ray",
        "tuberculosis chest infection",
        "dental tooth cavity"
    ]
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        results = engine.search(query, top_k=3)
        print(f"Top 3 results:")
        for idx, row in results.iterrows():
            print(f"  - {row['image_name']} ({row['category']}) - Score: {row['similarity']:.4f}")
    
    print("\n✓ Text embedding engine ready!")


if __name__ == "__main__":
    main()
