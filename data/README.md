# Data Directory

This directory stores:

- `images/` - All downloaded X-ray images (500+)
- `metadata.csv` - Image metadata (name, source, category)
- `text_embeddings.npy` - Pre-computed text embeddings
- `image_embeddings_clip.npy` - Pre-computed image embeddings (CLIP)
- `image_embeddings_resnet50.npy` - Pre-computed image embeddings (ResNet50, fallback)

## Generation

Run `python setup.py` to automatically populate this directory.

## Structure

```
data/
├── images/
│   ├── chest_00000.jpg
│   ├── chest_00001.jpg
│   ├── fracture_00000.jpg
│   └── ... (500+ images)
├── metadata.csv
├── text_embeddings.npy
└── image_embeddings_clip.npy
```
