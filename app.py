# -*- coding: utf-8 -*-
"""
X-Ray Image Search Interface
Streamlit web application for text and image-based search
"""

import os
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("FORCE_TF_AVAILABLE", "0")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
from PIL import Image
import pydicom
from pydicom.multival import MultiValue
import sys

# Add models to path
sys.path.append(str(Path(__file__).parent))



# Page configuration
st.set_page_config(
    page_title="X-Ray Image Search",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1E88E5;
        margin-bottom: 2rem;
    }
    .subheader {
        font-size: 1.5rem;
        color: #424242;
        margin-bottom: 1rem;
    }
    .result-card {
        border: 2px solid #E0E0E0;
        border-radius: 10px;
        padding: 10px;
        margin: 10px 0;
    }
    .similarity-score {
        font-weight: bold;
        color: #1E88E5;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_text_engine():
    """Load and cache text embedding engine"""
    try:
        from models.text_embeddings import TextEmbeddingEngine
        engine = TextEmbeddingEngine()
        engine.generate_embeddings()
        return engine
    except Exception as e:
        st.error(f"Error loading text engine: {str(e)}")
        return None


@st.cache_data
def load_metadata(metadata_path: Path) -> pd.DataFrame:
    """Load metadata from CSV and normalize categories."""
    df = pd.read_csv(metadata_path)
    if "category" in df.columns:
        df["category"] = df["category"].astype(str).str.strip().str.lower()
    return df


def _normalize_to_uint8(image_array: np.ndarray) -> np.ndarray:
    """Normalize a numpy array to uint8 for display."""
    image_array = image_array.astype(np.float32)
    min_val = float(np.min(image_array))
    max_val = float(np.max(image_array))
    if max_val == min_val:
        return np.zeros_like(image_array, dtype=np.uint8)
    normalized = (image_array - min_val) / (max_val - min_val)
    normalized = (normalized * 255.0).clip(0, 255)
    return normalized.astype(np.uint8)


def _first_value(value):
    """Extract first value from DICOM MultiValue or return float."""
    if isinstance(value, MultiValue):
        return float(value[0])
    return float(value)


def _load_dicom_image(image_path: Path) -> Image.Image:
    """Load a DICOM image and return a PIL Image for display."""
    dataset = pydicom.dcmread(str(image_path), force=False)
    if "PixelData" not in dataset:
        raise ValueError("DICOM file has no pixel data")

    pixel_array = dataset.pixel_array.astype(np.float32)
    slope = float(dataset.get("RescaleSlope", 1.0))
    intercept = float(dataset.get("RescaleIntercept", 0.0))
    pixel_array = pixel_array * slope + intercept

    if "WindowCenter" in dataset and "WindowWidth" in dataset:
        center = _first_value(dataset.WindowCenter)
        width = _first_value(dataset.WindowWidth)
        lower = center - width / 2.0
        upper = center + width / 2.0
        pixel_array = np.clip(pixel_array, lower, upper)

    if str(dataset.get("PhotometricInterpretation", "")).upper() == "MONOCHROME1":
        pixel_array = np.max(pixel_array) - pixel_array

    normalized = _normalize_to_uint8(pixel_array)

    if normalized.ndim == 2:
        return Image.fromarray(normalized)
    if normalized.ndim == 3:
        if normalized.shape[0] in (3, 4) and normalized.shape[-1] not in (3, 4):
            normalized = np.moveaxis(normalized, 0, -1)
        if normalized.shape[-1] == 1:
            normalized = normalized[..., 0]
        return Image.fromarray(normalized)

    raise ValueError("Unsupported DICOM image dimensions")


def load_image(image_path: Path) -> tuple[Image.Image | None, str | None]:
    """Load image from disk, with DICOM support and graceful error handling."""
    try:
        if image_path.suffix.lower() == ".dcm":
            return _load_dicom_image(image_path), None
        return Image.open(image_path), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


@st.cache_resource
def load_image_engine():
    """Load and cache image embedding engine"""
    try:
        # Try CLIP first
        try:
            import clip
            from models.image_embeddings import ImageEmbeddingEngine
            engine = ImageEmbeddingEngine(model_type='clip')
        except ImportError:
            from models.image_embeddings import ImageEmbeddingEngine
            engine = ImageEmbeddingEngine(model_type='resnet50')
        
        engine.generate_embeddings()
        return engine
    except Exception as e:
        st.error(f"Error loading image engine: {str(e)}")
        return None


def display_results(results_df, images_dir, search_mode):
    """
    Display search results in a grid
    
    Args:
        results_df: DataFrame with search results
        images_dir: Path to images directory
        search_mode: 'text' or 'image'
    """
    if len(results_df) == 0:
        st.warning("No results found. Try a different query or filter.")
        return
    
    # Display summary
    st.markdown(f"### 🔍 Found {len(results_df)} results")
    
    # Create grid layout
    cols_per_row = 3
    rows = (len(results_df) + cols_per_row - 1) // cols_per_row
    
    load_errors: list[str] = []

    for row_idx in range(rows):
        cols = st.columns(cols_per_row)
        
        for col_idx in range(cols_per_row):
            result_idx = row_idx * cols_per_row + col_idx
            
            if result_idx >= len(results_df):
                break
            
            row = results_df.iloc[result_idx]
            
            with cols[col_idx]:
                # Display image
                image_path = images_dir / row['image_name']
                
                if image_path.exists():
                    img, error = load_image(image_path)
                    if img is not None:
                        st.image(img, use_container_width=True)
                    else:
                        load_errors.append(f"{image_path.name}: {error}")
                        st.markdown("⚠️ Unable to render image")
                        st.caption(f"File: {image_path.name}")
                else:
                    load_errors.append(f"{image_path.name}: file not found")
                    st.markdown("⚠️ Image not found")
                    st.caption(f"File: {image_path.name}")
                
                # Display metadata
                st.markdown(f"**Category:** `{row['category']}`")
                st.markdown(f"**Similarity:** <span class='similarity-score'>{row['similarity']:.4f}</span>", 
                          unsafe_allow_html=True)
                st.markdown(f"**File:** `{row['image_name']}`")
                
                # Expandable details
                with st.expander("More Info"):
                    st.write(f"**Source:** {row['source_url']}")
                    if 'original_name' in row:
                        st.write(f"**Original Name:** {row['original_name']}")

    if load_errors:
        st.info(
            f"{len(load_errors)} image(s) could not be rendered. "
            "DICOM files without readable pixel data or missing files are skipped gracefully."
        )


def main():
    """
    Main Streamlit application
    """
    # Header
    st.markdown("<div class='main-header'>🔍 X-Ray Image Search</div>", 
                unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #666;'>Search X-ray images using text descriptions or reverse image search</p>", 
                unsafe_allow_html=True)
    
    # Load metadata first
    metadata_path = Path("data") / "metadata.csv"
    if not metadata_path.exists():
        st.error("⚠️ Metadata not found. Please run the data loader first.")
        st.info("💡 Run `python data_loader.py` to download datasets and create metadata.csv.")
        return

    metadata_df = load_metadata(metadata_path)

    # Load engines
    with st.spinner("Loading AI models... This may take a moment on first run."):
        text_engine = load_text_engine()
        image_engine = load_image_engine()
    
    if text_engine is None or image_engine is None:
        st.error("⚠️ Failed to load search engines. Please ensure data is prepared.")
        st.info("💡 Run `python data_loader.py` to download datasets first.")
        return
    
    # Get statistics
    text_stats = text_engine.get_statistics()
    image_stats = image_engine.get_statistics()
    
    # Sidebar
    st.sidebar.markdown("## ⚙️ Search Settings")
    
    # Search mode
    search_mode = st.sidebar.radio(
        "Search Mode",
        ["Text Search", "Image Search (Reverse)"],
        help="Choose between text-based or image-based search"
    )
    
    # Number of results
    top_k = st.sidebar.slider(
        "Number of Results",
        min_value=5,
        max_value=20,
        value=10,
        step=1,
        help="Number of similar images to display"
    )
    
    # Category filter
    categories = ['All']
    if not metadata_df.empty and 'category' in metadata_df.columns:
        categories += sorted(metadata_df['category'].dropna().unique().tolist())
    category_filter = st.sidebar.selectbox(
        "Filter by Category",
        categories,
        help="Filter results by X-ray category"
    )
    
    # Dataset statistics
    st.sidebar.markdown("---")
    st.sidebar.markdown("## 📊 Dataset Info")
    total_images = len(metadata_df)
    category_count = metadata_df['category'].nunique() if 'category' in metadata_df.columns else 0
    st.sidebar.metric("Total Images", total_images)
    st.sidebar.metric("Categories", category_count)
    st.sidebar.metric("Text Model", text_stats.get('model_name', text_engine.model_name) if text_stats else text_engine.model_name)
    st.sidebar.metric("Image Model", image_stats.get('model_type', getattr(image_engine, 'model_type', 'N/A')).upper() if image_stats else getattr(image_engine, 'model_type', 'N/A').upper())
    
    # Category distribution
    with st.sidebar.expander("Category Distribution"):
        if not metadata_df.empty and 'category' in metadata_df.columns:
            category_counts = metadata_df['category'].value_counts().to_dict()
            for cat, count in category_counts.items():
                st.write(f"• **{cat}:** {count}")
    
    # Main content
    st.markdown("---")
    
    # Search interface
    if search_mode == "Text Search":
        st.markdown("### 📝 Text-Based Search")
        st.markdown("Enter a description of the X-ray image you're looking for")
        
        # Example queries (only show if category exists)
        example_query_map = {
            "chest": "chest x-ray pneumonia",
            "fracture": "fractured hand bone x-ray",
            "tuberculosis": "tuberculosis chest infection",
            "dental": "dental tooth cavity",
            "bone": "broken arm injury",
            "body_part": "body part x-ray",
        }
        available_examples = [
            example_query_map[cat]
            for cat in metadata_df["category"].unique().tolist()
            if cat in example_query_map
        ]
        if available_examples:
            with st.expander("💡 Example Queries"):
                st.markdown("\n".join([f"- `{q}`" for q in available_examples]))
        
        # Text input
        query = st.text_input(
            "Search Query",
            placeholder="e.g., fractured hand x-ray",
            help="Describe the X-ray image you want to find"
        )
        
        # Search button
        if st.button("🔍 Search", type="primary", use_container_width=True):
            if query.strip():
                with st.spinner("Searching..."):
                    # Perform text search
                    results = text_engine.search(
                        query=query,
                        top_k=top_k,
                        category_filter=category_filter if category_filter != 'All' else None
                    )
                    
                    # Display results
                    st.markdown("---")
                    display_results(results, text_engine.data_dir / "images", "text")
            else:
                st.warning("Please enter a search query")
    
    else:  # Image Search
        st.markdown("### 🖼️ Image-Based Search (Reverse Search)")
        st.markdown("Upload an X-ray image to find similar images")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Upload X-Ray Image",
            type=['jpg', 'jpeg', 'png', 'bmp'],
            help="Upload an X-ray image to find similar images in the database"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.markdown("#### Uploaded Image")
                img = Image.open(uploaded_file)
                st.image(img, use_container_width=True)
            
            with col2:
                # Search button
                if st.button("🔍 Find Similar Images", type="primary", use_container_width=True):
                    with st.spinner("Analyzing image and searching..."):
                        # Save temporary image
                        temp_path = Path("temp_query_image.jpg")
                        img_to_save = img
                        if img.mode not in ("RGB", "L"):
                            img_to_save = img.convert("RGB")
                        img_to_save.save(temp_path, format="JPEG")
                        
                        try:
                            # Perform image search
                            results = image_engine.search_by_image(
                                query_image_path=temp_path,
                                top_k=top_k,
                                category_filter=category_filter if category_filter != 'All' else None
                            )
                            
                            # Clean up
                            temp_path.unlink()
                            
                            # Display results
                            st.markdown("---")
                            display_results(results, image_engine.data_dir / "images", "image")
                            
                        except Exception as e:
                            st.error(f"Error during search: {str(e)}")
                            if temp_path.exists():
                                temp_path.unlink()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #999; padding: 20px;'>
        <p>X-Ray Image Search System | Powered by CLIP & Sentence-Transformers</p>
        <p>Machine Learning Assignment | 2026</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
