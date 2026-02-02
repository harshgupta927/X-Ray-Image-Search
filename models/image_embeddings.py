"""
Image Embedding Module
Generates and manages image embeddings for X-ray image search
Uses CLIP for cross-modal search (best for medical images)
"""

import numpy as np
import pandas as pd
from pathlib import Path
from PIL import Image
import torch
import torch.nn as nn
from torchvision import transforms
from tqdm import tqdm
import pickle
from sklearn.metrics.pairwise import cosine_similarity

# Try to import CLIP, fallback to ResNet50
try:
    import clip  # type: ignore
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False
    from torchvision import models  # type: ignore


class ImageEmbeddingEngine:
    """
    Handles image-based search using deep learning embeddings
    """
    
    def __init__(self, model_type='clip', data_dir='data'):
        """
        Initialize image embedding engine
        
        Args:
            model_type: 'clip' or 'resnet50'
            data_dir: Directory containing images and metadata
        """
        self.model_type = model_type
        self.data_dir = Path(data_dir)
        self.images_dir = self.data_dir / "images"
        self.metadata_path = self.data_dir / "metadata.csv"
        self.embeddings_path = self.data_dir / f"image_embeddings_{model_type}.npy"
        self.model_path = self.data_dir / f"image_model_info_{model_type}.pkl"
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {self.device}")
        
        # Initialize model
        self._load_model()
        
        self.metadata = None
        self.embeddings = None
        
    def _load_model(self):
        """
        Load the embedding model
        """
        if self.model_type == 'clip' and CLIP_AVAILABLE:
            print("Loading CLIP model (ViT-B/32)...")
            self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)  # type: ignore
            self.model.eval()
            print("✓ CLIP model loaded successfully")
            
        elif self.model_type == 'resnet50' or not CLIP_AVAILABLE:
            print("Loading ResNet50 model...")
            self.model_type = 'resnet50'
            
            # Load pretrained ResNet50
            from torchvision import models as torch_models  # type: ignore
            resnet = torch_models.resnet50(pretrained=True)
            # Remove final classification layer
            self.model = nn.Sequential(*list(resnet.children())[:-1])
            self.model = self.model.to(self.device)
            self.model.eval()
            
            # Define preprocessing
            self.preprocess = transforms.Compose([
                transforms.Resize(256),
                transforms.CenterCrop(224),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                                   std=[0.229, 0.224, 0.225])
            ])
            print("✓ ResNet50 model loaded successfully")
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def _extract_embedding(self, image_path):
        """
        Extract embedding from a single image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Embedding vector as numpy array
        """
        try:
            # Load and preprocess image
            image = Image.open(image_path).convert('RGB')
            
            if self.model_type == 'clip':
                image_input = self.preprocess(image).unsqueeze(0).to(self.device)
                with torch.no_grad():
                    embedding = self.model.encode_image(image_input)
                    embedding = embedding.cpu().numpy().flatten()
            else:  # resnet50
                image_input = self.preprocess(image).unsqueeze(0).to(self.device)
                with torch.no_grad():
                    embedding = self.model(image_input)
                    embedding = embedding.cpu().numpy().flatten()
            
            # Normalize embedding
            embedding = embedding / np.linalg.norm(embedding)
            return embedding
            
        except Exception as e:
            print(f"Error processing {image_path}: {str(e)}")
            return None
    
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
            print("Loading existing image embeddings...")
            self.embeddings = np.load(self.embeddings_path)
            if self.embeddings.shape[0] != len(self.metadata):
                print("Metadata size changed. Regenerating image embeddings...")
                self.embeddings = None
            else:
                print(f"✓ Loaded embeddings: {self.embeddings.shape}")
                return
        
        # Generate embeddings
        print(f"Generating image embeddings using {self.model_type.upper()}...")
        embeddings_list = []
        valid_indices = []
        
        for idx, row in tqdm(self.metadata.iterrows(), total=len(self.metadata)):
            image_path = self.images_dir / row['image_name']
            
            if not image_path.exists():
                print(f"Warning: Image not found: {image_path}")
                continue
            
            embedding = self._extract_embedding(image_path)
            
            if embedding is not None:
                embeddings_list.append(embedding)
                valid_indices.append(idx)
        
        # Convert to numpy array
        self.embeddings = np.array(embeddings_list)
        
        # Update metadata to only include successfully processed images
        self.metadata = self.metadata.iloc[valid_indices].reset_index(drop=True)
        
        # Save embeddings and metadata
        np.save(self.embeddings_path, self.embeddings)
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model_type': self.model_type,
                'embedding_dim': self.embeddings.shape[1]
            }, f)
        
        print(f"✓ Embeddings saved: {self.embeddings.shape}")
        print(f"✓ Saved to: {self.embeddings_path}")
    
    def search_by_image(self, query_image_path, top_k=10, category_filter=None):
        """
        Search for similar images using an uploaded image
        
        Args:
            query_image_path: Path to query image
            top_k: Number of results to return
            category_filter: Filter by category (optional)
            
        Returns:
            DataFrame with search results and similarity scores
        """
        if self.embeddings is None:
            raise ValueError("Embeddings not generated. Call generate_embeddings() first.")
        
        # Extract query embedding
        query_embedding = self._extract_embedding(query_image_path)
        
        if query_embedding is None:
            raise ValueError("Failed to process query image")
        
        # Compute similarities
        query_embedding = query_embedding.reshape(1, -1)
        similarities = cosine_similarity(query_embedding, self.embeddings)[0]
        
        # Create results DataFrame
        if self.metadata is None:
            raise ValueError("Metadata not loaded. Run generate_embeddings() first.")
        results_df = self.metadata.copy()
        results_df['similarity'] = similarities
        
        # Apply category filter if specified
        if category_filter and category_filter != 'All':
            results_df = results_df[results_df['category'] == category_filter]
        
        # Sort by similarity
        results_df = results_df.sort_values('similarity', ascending=False)
        
        # Return top K results
        return results_df.head(top_k)
    
    def search_by_text(self, query_text, top_k=10, category_filter=None):
        """
        Search for images using text query (only works with CLIP)
        
        Args:
            query_text: Text query
            top_k: Number of results to return
            category_filter: Filter by category (optional)
            
        Returns:
            DataFrame with search results and similarity scores
        """
        if self.model_type != 'clip':
            raise NotImplementedError("Text search only available with CLIP model")
        
        if self.embeddings is None:
            raise ValueError("Embeddings not generated. Call generate_embeddings() first.")
        
        # Encode text query
        text_input = clip.tokenize([query_text]).to(self.device)
        with torch.no_grad():
            text_embedding = self.model.encode_text(text_input)
            text_embedding = text_embedding.cpu().numpy().flatten()
        
        # Normalize
        text_embedding = text_embedding / np.linalg.norm(text_embedding)
        
        # Compute similarities
        text_embedding = text_embedding.reshape(1, -1)
        similarities = cosine_similarity(text_embedding, self.embeddings)[0]
        
        # Create results DataFrame
        if self.metadata is None:
            raise ValueError("Metadata not loaded. Run generate_embeddings() first.")
        results_df = self.metadata.copy()
        results_df['similarity'] = similarities
        results_df['query'] = query_text
        
        # Apply category filter if specified
        if category_filter and category_filter != 'All':
            results_df = results_df[results_df['category'] == category_filter]
        
        # Sort by similarity
        results_df = results_df.sort_values('similarity', ascending=False)
        
        # Return top K results
        return results_df.head(top_k)
    
    def get_statistics(self):
        """
        Get statistics about the image embedding engine
        """
        if self.embeddings is None or self.metadata is None:
            return None
        
        return {
            'model_type': self.model_type,
            'num_images': len(self.metadata),
            'embedding_dim': self.embeddings.shape[1],
            'categories': self.metadata['category'].unique().tolist(),
            'category_counts': self.metadata['category'].value_counts().to_dict()
        }


def main():
    """
    Main execution for image embedding generation
    """
    print("\n" + "="*80)
    print(" IMAGE EMBEDDING ENGINE")
    print("="*80 + "\n")
    
    # Try CLIP first, fallback to ResNet50
    model_type = 'clip' if CLIP_AVAILABLE else 'resnet50'
    
    # Initialize engine
    engine = ImageEmbeddingEngine(model_type=model_type)
    
    # Generate embeddings
    engine.generate_embeddings()
    
    # Display statistics
    stats = engine.get_statistics()
    if stats:
        print("\n" + "="*80)
        print("ENGINE STATISTICS")
        print("="*80)
        print(f"Model: {stats['model_type'].upper()}")
        print(f"Total images: {stats['num_images']}")
        print(f"Embedding dimension: {stats['embedding_dim']}")
        print(f"\nCategory distribution:")
        for cat, count in stats['category_counts'].items():
            print(f"  {cat}: {count}")
    
    print("\n✓ Image embedding engine ready!")


if __name__ == "__main__":
    main()
