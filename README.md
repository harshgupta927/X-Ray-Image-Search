# X-Ray Image Search Interface

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.24.0-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A powerful image search system for X-ray images supporting both **text-based search** and **image-based (reverse) search**. Built with state-of-the-art deep learning models (CLIP & Sentence-Transformers).

---

## 📋 Project Overview

This system enables medical professionals and researchers to search through a large collection of X-ray images using either:

1. **Text Search**: Natural language descriptions (e.g., "fractured hand bone x-ray")
2. **Image Search**: Upload an X-ray to find similar images (reverse search)

### Key Features

✅ **500+ X-ray images** from 6 diverse Kaggle datasets  
✅ **Multi-category support**: chest, fracture, tuberculosis, dental, bone, body parts  
✅ **Dual search modes**: Text and image-based  
✅ **State-of-the-art models**: CLIP (ViT-B/32) + Sentence-Transformers  
✅ **Fast similarity search**: Cosine similarity with pre-computed embeddings  
✅ **Interactive UI**: Clean Streamlit interface  
✅ **Category filtering**: Filter results by X-ray type  
✅ **Configurable results**: Choose 5-20 results

---

## 🗂️ Project Structure

```
xray-image-search/
│
├── data/
│   ├── images/                    # All X-ray images (500+)
│   ├── metadata.csv               # Image metadata (name, source, category)
│   ├── text_embeddings.npy        # Pre-computed text embeddings
│   └── image_embeddings_clip.npy  # Pre-computed image embeddings
│
├── models/
│   ├── __init__.py
│   ├── text_embeddings.py         # Text embedding engine (Sentence-BERT)
│   └── image_embeddings.py        # Image embedding engine (CLIP/ResNet50)
│
├── app.py                         # Streamlit web application
├── data_loader.py                 # Dataset downloader using KaggleHub
├── setup.py                       # Complete setup orchestrator
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── report.pdf                     # Project report (1-2 pages)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Kaggle API credentials (for dataset download)
- 5GB free disk space
- GPU recommended (optional, CPU works fine)

### Installation

1. **Clone/Download the project**:

   ```bash
   cd xray-image-search
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Kaggle API** (required for dataset download):
   - Go to https://www.kaggle.com/settings/account
   - Click "Create New API Token"
   - Save `kaggle.json` to:
     - Windows: `C:\Users\<YourUsername>\.kaggle\kaggle.json`
     - Linux/Mac: `~/.kaggle/kaggle.json`

4. **Run complete setup** (downloads data + generates embeddings):

   ```bash
   python setup.py
   ```

   This will:
   - Download 500+ X-ray images from 6 Kaggle datasets
   - Create metadata.csv
   - Generate text embeddings (Sentence-Transformers)
   - Generate image embeddings (CLIP or ResNet50)
   - Takes ~10-30 minutes depending on internet speed

5. **Launch the application**:

   ```bash
   streamlit run app.py
   ```

6. **Open browser** at `http://localhost:8501`

---

## 📊 Datasets Used

| Dataset                          | Source | Category     | Approx. Images |
| -------------------------------- | ------ | ------------ | -------------- |
| NIH Chest X-rays Sample          | Kaggle | chest        | 100+           |
| Fracture Multi-Region            | Kaggle | fracture     | 100+           |
| Tuberculosis Chest X-ray         | Kaggle | tuberculosis | 100+           |
| Dental Radiography               | Kaggle | dental       | 50+            |
| Bone Fracture Detection          | Kaggle | bone         | 100+           |
| UNIFESP Body Part Classification | Kaggle | body_part    | 100+           |

**Total**: 500+ images across 6 categories

All datasets downloaded via **KaggleHub API** for reproducibility.

---

## 🧠 Technical Architecture

### Text-Based Search

```
User Query → Sentence-BERT Encoder → Query Embedding
                                           ↓
                                    Cosine Similarity
                                           ↓
         Pre-computed Text Embeddings (all images)
                                           ↓
                                    Top-K Results
```

**Model**: `all-MiniLM-L6-v2` (384-dimensional embeddings)  
**Similarity**: Cosine similarity

### Image-Based Search

```
Uploaded Image → CLIP/ResNet50 → Image Embedding
                                       ↓
                                 Cosine Similarity
                                       ↓
        Pre-computed Image Embeddings (all images)
                                       ↓
                                 Top-K Results
```

**Model**: CLIP ViT-B/32 (preferred) or ResNet50 (fallback)  
**Preprocessing**: Resize → Center crop → Normalize  
**Similarity**: Cosine similarity

### Why These Models?

- **CLIP**: Pre-trained on 400M image-text pairs, excellent for cross-modal search
- **Sentence-Transformers**: Optimized for semantic similarity
- **Cosine Similarity**: Fast, efficient for high-dimensional embeddings

---

## 💻 Usage Examples

### Text Search

1. Select "Text Search" mode
2. Enter query: `"fractured hand bone x-ray"`
3. Adjust number of results (5-20)
4. Optional: Filter by category
5. Click "Search"

**Example Queries**:

- `"tuberculosis chest x-ray lung infection"`
- `"dental cavity tooth decay"`
- `"broken arm fracture"`
- `"chest x-ray pneumonia"`

### Image Search

1. Select "Image Search (Reverse)" mode
2. Upload an X-ray image (JPG, PNG)
3. Click "Find Similar Images"
4. View results ranked by similarity

---

## 📈 Performance

- **Dataset Size**: 500+ images
- **Text Embedding Generation**: ~1-2 minutes
- **Image Embedding Generation**: ~5-15 minutes (GPU) / 20-40 minutes (CPU)
- **Search Speed**: <100ms per query (pre-computed embeddings)
- **Accuracy**: High semantic relevance for medical terminology

---

## 🛠️ Advanced Usage

### Manual Data Download

```python
from data_loader import XRayDataLoader

loader = XRayDataLoader()
loader.download_datasets()
```

### Generate Embeddings Separately

```python
from models.text_embeddings import TextEmbeddingEngine
from models.image_embeddings import ImageEmbeddingEngine

# Text embeddings
text_engine = TextEmbeddingEngine()
text_engine.generate_embeddings()

# Image embeddings
image_engine = ImageEmbeddingEngine(model_type='clip')
image_engine.generate_embeddings()
```

### Programmatic Search

```python
# Text search
results = text_engine.search("chest x-ray", top_k=10)

# Image search
results = image_engine.search_by_image("query.jpg", top_k=10)
```

---

## 🔧 Configuration

### Change Models

Edit `models/text_embeddings.py`:

```python
engine = TextEmbeddingEngine(model_name='all-mpnet-base-v2')
```

Edit `models/image_embeddings.py`:

```python
engine = ImageEmbeddingEngine(model_type='resnet50')  # or 'clip'
```

### Adjust Search Results

In `app.py`, modify the sidebar slider:

```python
top_k = st.sidebar.slider("Number of Results", min_value=5, max_value=50, value=10)
```

---

## 📝 Assignment Requirements Checklist

✅ Minimum 500 X-ray images  
✅ At least 5 different public datasets (used 6)  
✅ Categories: chest, fracture, dental, tuberculosis, bone, body part  
✅ Metadata CSV with image_name, source_url, category  
✅ Text-based search using Sentence Transformers  
✅ Image-based search using CLIP (ViT)  
✅ Cosine similarity for ranking  
✅ Returns top 5-10 results (configurable 5-20)  
✅ Simple Streamlit UI  
✅ Report included (report.pdf)

---

## 🐛 Troubleshooting

### "Kaggle API credentials not found"

- Ensure `kaggle.json` is in the correct location
- Verify JSON format: `{"username": "...", "key": "..."}`

### "CLIP not available"

- Install: `pip install git+https://github.com/openai/CLIP.git`
- Or use ResNet50 fallback (automatic)

### "Out of memory" during embedding generation

- Reduce batch size in `models/text_embeddings.py` (line 94)
- Use CPU instead of GPU
- Process images in smaller batches

### Slow search performance

- Ensure embeddings are pre-computed (`.npy` files exist)
- Check that `@st.cache_resource` is working

---

## 📚 Dependencies

Core libraries:

- `torch` + `torchvision`: Deep learning
- `sentence-transformers`: Text embeddings
- `clip-by-openai`: Image embeddings
- `streamlit`: Web UI
- `kagglehub`: Dataset download
- `scikit-learn`: Cosine similarity
- `pandas`, `numpy`: Data processing

See `requirements.txt` for complete list.

---

## 🎯 Future Improvements

- [ ] Add more X-ray categories (MRI, CT scans)
- [ ] Implement fine-tuning on medical data
- [ ] Add multi-GPU support for faster processing
- [ ] Export search results to CSV/JSON
- [ ] Add user authentication
- [ ] Implement query expansion
- [ ] Support DICOM format
- [ ] Add explainability (attention maps)

---

## 📄 License

This project is created for educational purposes as part of a Machine Learning assignment.

---

## 👨‍💻 Author

**Machine Learning Assignment**  
Date: January 2026

---

## 🙏 Acknowledgments

- Kaggle dataset contributors
- OpenAI for CLIP model
- Sentence-Transformers team
- Streamlit for the UI framework

---

## 📧 Contact

For questions or issues, please contact the project maintainer.

---

**⭐ If you find this project useful, please star the repository!**
# X-Ray-Image-Search
