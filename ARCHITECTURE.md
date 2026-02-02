# 🏗️ System Architecture Diagrams

Visual representation of the X-Ray Image Search System architecture.

---

## 📊 High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LAYER                               │
│                                                                   │
│  ┌────────────────┐              ┌──────────────────┐           │
│  │  Web Browser   │              │  Local Machine   │           │
│  │  (Any Device)  │◄────HTTP────►│  Port 8501       │           │
│  └────────────────┘              └──────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                             │
│                      (Streamlit UI)                              │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  app.py                                                  │   │
│  │  ┌───────────────┐        ┌───────────────────────┐    │   │
│  │  │  Text Search  │        │  Image Upload Widget  │    │   │
│  │  │  Input Box    │        │  (Browse Files)       │    │   │
│  │  └───────────────┘        └───────────────────────┘    │   │
│  │                                                          │   │
│  │  ┌────────────────────────────────────────────────┐    │   │
│  │  │  Results Display                                │    │   │
│  │  │  • Grid layout (3 columns)                     │    │   │
│  │  │  • Image thumbnails                            │    │   │
│  │  │  • Similarity scores                           │    │   │
│  │  │  • Metadata (category, filename)               │    │   │
│  │  └────────────────────────────────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                          │
│                    (Search Engines)                              │
│                                                                   │
│  ┌──────────────────────┐         ┌────────────────────────┐   │
│  │  Text Engine         │         │  Image Engine          │   │
│  │  (text_embeddings.py)│         │  (image_embeddings.py) │   │
│  │                      │         │                        │   │
│  │  • Sentence-BERT     │         │  • CLIP (ViT-B/32)    │   │
│  │  • 384D embeddings   │         │  • 512D embeddings    │   │
│  │  • Query encoding    │         │  • Image encoding     │   │
│  │  • Similarity match  │         │  • Similarity match   │   │
│  └──────────────────────┘         └────────────────────────┘   │
│                              │                                   │
│                              │                                   │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │            Similarity Engine                             │   │
│  │            (Cosine Similarity)                          │   │
│  │                                                          │   │
│  │  similarity = dot(query, corpus) / (||query|| * ||corpus||) │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                │
│                                                                   │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │
│  │  Images        │  │  Embeddings      │  │  Metadata       │ │
│  │  (data/images/)│  │  (.npy files)    │  │  (metadata.csv) │ │
│  │                │  │                  │  │                 │ │
│  │  • 500+ X-rays │  │  • Text: 384D    │  │  • image_name   │ │
│  │  • JPG/PNG     │  │  • Image: 512D   │  │  • source_url   │ │
│  │  • 6 categories│  │  • Pre-computed  │  │  • category     │ │
│  └────────────────┘  └──────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DATA ACQUISITION LAYER                        │
│                    (data_loader.py)                              │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  KaggleHub API Integration                               │   │
│  │  • Downloads 6 datasets                                  │   │
│  │  • Organizes images                                      │   │
│  │  • Creates metadata                                      │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Diagram

### Text-Based Search Flow

```
┌──────────────┐
│  User Query  │
│  "fractured  │
│   hand x-ray"│
└──────────────┘
       │
       │ 1. Input
       ▼
┌──────────────────────┐
│  Streamlit UI        │
│  (app.py)            │
└──────────────────────┘
       │
       │ 2. Process Query
       ▼
┌──────────────────────────┐
│  TextEmbeddingEngine     │
│  • Load Sentence-BERT    │
│  • Encode query to 384D  │
└──────────────────────────┘
       │
       │ 3. Query Embedding [384D vector]
       ▼
┌─────────────────────────────────┐
│  Pre-computed Corpus Embeddings │
│  • 500+ text descriptions       │
│  • Each: 384D vector            │
└─────────────────────────────────┘
       │
       │ 4. Compare
       ▼
┌──────────────────────┐
│  Cosine Similarity   │
│  • Compute for all   │
│  • Sort by score     │
└──────────────────────┘
       │
       │ 5. Similarity Scores [500+ values]
       ▼
┌──────────────────────┐
│  Top-K Selection     │
│  • Select top 10     │
│  • Apply filters     │
└──────────────────────┘
       │
       │ 6. Top 10 Results
       ▼
┌──────────────────────┐
│  Results Display     │
│  • Show images       │
│  • Show scores       │
│  • Show metadata     │
└──────────────────────┘
       │
       │ 7. Render
       ▼
┌──────────────────────┐
│  User sees results   │
│  in browser          │
└──────────────────────┘
```

### Image-Based Search Flow

```
┌──────────────┐
│ User Uploads │
│   X-ray      │
│   Image      │
└──────────────┘
       │
       │ 1. Upload
       ▼
┌──────────────────────┐
│  Streamlit UI        │
│  (file uploader)     │
└──────────────────────┘
       │
       │ 2. Process Image
       ▼
┌──────────────────────────┐
│  ImageEmbeddingEngine    │
│  • Load CLIP model       │
│  • Preprocess image      │
│  • Encode to 512D        │
└──────────────────────────┘
       │
       │ 3. Query Embedding [512D vector]
       ▼
┌─────────────────────────────────┐
│  Pre-computed Image Embeddings  │
│  • 500+ image embeddings        │
│  • Each: 512D vector            │
└─────────────────────────────────┘
       │
       │ 4. Compare
       ▼
┌──────────────────────┐
│  Cosine Similarity   │
│  • Compute for all   │
│  • Sort by score     │
└──────────────────────┘
       │
       │ 5. Similarity Scores [500+ values]
       ▼
┌──────────────────────┐
│  Top-K Selection     │
│  • Select top 10     │
│  • Apply filters     │
└──────────────────────┘
       │
       │ 6. Top 10 Similar Images
       ▼
┌──────────────────────┐
│  Results Display     │
│  • Show images       │
│  • Show scores       │
│  • Show metadata     │
└──────────────────────┘
       │
       │ 7. Render
       ▼
┌──────────────────────┐
│  User sees similar   │
│  X-rays in browser   │
└──────────────────────┘
```

---

## 🗄️ Database Schema

### metadata.csv Structure

```
┌────────────────────────────────────────────────────────┐
│  image_name  │ source_url        │ category   │ ...    │
├────────────────────────────────────────────────────────┤
│  chest_00001 │ kaggle.com/nih... │ chest      │ ...    │
│  chest_00002 │ kaggle.com/nih... │ chest      │ ...    │
│  fracture_001│ kaggle.com/bma... │ fracture   │ ...    │
│  tuberc_0001 │ kaggle.com/taw... │tuberculosis│ ...    │
│  dental_0001 │ kaggle.com/imt... │ dental     │ ...    │
│  bone_00001  │ kaggle.com/vup... │ bone       │ ...    │
│  body_00001  │ kaggle.com/fel... │ body_part  │ ...    │
│  ...         │ ...               │ ...        │ ...    │
│  (500+ rows) │                   │            │        │
└────────────────────────────────────────────────────────┘
```

**Columns**:

- `image_name` (STRING): Unique identifier for image file
- `source_url` (STRING): Kaggle dataset URL
- `category` (STRING): X-ray type (chest, fracture, etc.)
- `original_name` (STRING): Original filename from dataset

---

## 🧩 Module Architecture

### Core Modules

```
xray-image-search/
│
├── 🎨 Presentation Layer
│   └── app.py
│       ├── UI Components (Streamlit)
│       ├── Search Interfaces
│       ├── Results Display
│       └── User Interactions
│
├── 🧠 Business Logic Layer
│   └── models/
│       ├── text_embeddings.py
│       │   ├── TextEmbeddingEngine class
│       │   ├── generate_embeddings()
│       │   ├── search()
│       │   └── get_statistics()
│       │
│       └── image_embeddings.py
│           ├── ImageEmbeddingEngine class
│           ├── generate_embeddings()
│           ├── search_by_image()
│           └── get_statistics()
│
├── 📊 Data Layer
│   ├── data_loader.py
│   │   ├── XRayDataLoader class
│   │   ├── download_datasets()
│   │   ├── _process_dataset()
│   │   └── load_metadata()
│   │
│   └── data/
│       ├── images/ (500+ files)
│       ├── metadata.csv
│       ├── text_embeddings.npy
│       └── image_embeddings_clip.npy
│
├── 🔧 Utility Layer
│   ├── utils.py
│   │   ├── cosine_similarity_manual()
│   │   ├── normalize_embedding()
│   │   ├── validate_image_path()
│   │   └── check_system_requirements()
│   │
│   └── setup.py
│       └── Orchestrates complete setup
│
└── 🧪 Testing Layer
    └── test_system.py
        ├── TestUtils
        ├── TestTextEmbedding
        ├── TestImageEmbedding
        └── test_integration()
```

---

## 🔀 Workflow Sequence Diagram

```
User          UI           Text Engine    Image Engine    Data Layer
 │             │                │               │             │
 │──Launch───►│                │               │             │
 │            │─Load Models───►│               │             │
 │            │                │─Load Model───►│             │
 │            │                │               │──Load Data─►│
 │            │◄──Models Ready─┘               │             │
 │◄─UI Ready──│                                │             │
 │            │                                │             │
 │──Search───►│                                │             │
 │  Query     │                                │             │
 │            │─Encode Query──►│               │             │
 │            │                │─Compute Sim──►│             │
 │            │                │               │──Get Data──►│
 │            │                │◄─Scores───────┤             │
 │            │◄─Results───────┤               │             │
 │◄─Display───│                │               │             │
 │  Results   │                │               │             │
```

---

## 📦 Deployment Architecture

### Local Deployment

```
┌─────────────────────────────────────┐
│      Local Machine                   │
│                                      │
│  ┌────────────────────────────┐    │
│  │  Python Environment        │    │
│  │  • Python 3.8+             │    │
│  │  • PyTorch                 │    │
│  │  • Streamlit               │    │
│  │  • CLIP                    │    │
│  └────────────────────────────┘    │
│                                      │
│  ┌────────────────────────────┐    │
│  │  Application Server        │    │
│  │  Streamlit (localhost:8501)│    │
│  └────────────────────────────┘    │
│                                      │
│  ┌────────────────────────────┐    │
│  │  File System               │    │
│  │  • data/images/            │    │
│  │  • data/*.npy              │    │
│  │  • data/metadata.csv       │    │
│  └────────────────────────────┘    │
└─────────────────────────────────────┘
                │
                │ HTTP
                ▼
┌─────────────────────────────────────┐
│      Web Browser                     │
│      (localhost:8501)                │
└─────────────────────────────────────┘
```

### Cloud Deployment (Optional)

```
┌─────────────────────────────────────────┐
│      Streamlit Cloud                     │
│                                          │
│  ┌────────────────────────────────┐    │
│  │  Application Instance          │    │
│  │  • Auto-scaled                 │    │
│  │  • HTTPS enabled               │    │
│  │  • Custom domain (optional)    │    │
│  └────────────────────────────────┘    │
│                                          │
│  ┌────────────────────────────────┐    │
│  │  Git Repository (GitHub)       │    │
│  │  • Source code                 │    │
│  │  • Auto-deploy on push         │    │
│  └────────────────────────────────┘    │
│                                          │
│  ┌────────────────────────────────┐    │
│  │  Secrets Management            │    │
│  │  • Kaggle API credentials      │    │
│  └────────────────────────────────┘    │
└─────────────────────────────────────────┘
                │
                │ HTTPS
                ▼
┌─────────────────────────────────────────┐
│      Users Worldwide                     │
│      (your-app.streamlit.app)           │
└─────────────────────────────────────────┘
```

---

## 🔐 Security Architecture

```
┌─────────────────────────────────────┐
│      Security Layers                 │
│                                      │
│  1. Input Validation                │
│     • File type checking            │
│     • File size limits              │
│     • Query sanitization            │
│                                      │
│  2. API Authentication              │
│     • Kaggle API key                │
│     • Stored securely               │
│     • Never exposed to client       │
│                                      │
│  3. Data Privacy                    │
│     • No user data collected        │
│     • Local processing only         │
│     • No external API calls         │
│                                      │
│  4. Error Handling                  │
│     • Graceful error messages       │
│     • No sensitive data in logs     │
│     • Exception catching            │
└─────────────────────────────────────┘
```

---

## 📈 Performance Architecture

### Optimization Strategies

```
┌─────────────────────────────────────────────────┐
│      Performance Optimizations                   │
│                                                  │
│  1. Pre-computed Embeddings                     │
│     ┌────────────────────────────────────┐     │
│     │  Generate Once: 10-30 min          │     │
│     │  Search Time: <100ms               │     │
│     │  Storage: ~50MB (500 images)       │     │
│     └────────────────────────────────────┘     │
│                                                  │
│  2. Streamlit Caching                           │
│     ┌────────────────────────────────────┐     │
│     │  @st.cache_resource                │     │
│     │  • Models loaded once              │     │
│     │  • Embeddings loaded once          │     │
│     │  • Fast subsequent searches        │     │
│     └────────────────────────────────────┘     │
│                                                  │
│  3. Vectorized Operations                       │
│     ┌────────────────────────────────────┐     │
│     │  NumPy broadcasting                │     │
│     │  • Batch cosine similarity         │     │
│     │  • O(N) instead of O(N²)           │     │
│     └────────────────────────────────────┘     │
│                                                  │
│  4. GPU Acceleration (Optional)                 │
│     ┌────────────────────────────────────┐     │
│     │  PyTorch CUDA support              │     │
│     │  • 3-5x faster embedding gen       │     │
│     │  • Automatic fallback to CPU       │     │
│     └────────────────────────────────────┘     │
└─────────────────────────────────────────────────┘
```

---

**For more details, see:**

- [README.md](README.md) - Complete documentation
- [REPORT.md](REPORT.md) - Technical report
- [WORKFLOW.md](WORKFLOW.md) - Step-by-step guide
