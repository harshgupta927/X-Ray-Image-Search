"""
Data Loader Module
Downloads X-ray datasets from Kaggle and creates metadata.csv
"""

import os
import re
import shutil
import hashlib
import pandas as pd
from pathlib import Path
from tqdm import tqdm
import kagglehub

class XRayDataLoader:
    """
    Handles downloading and organizing X-ray datasets from Kaggle
    """
    
    def __init__(self, output_dir="data"):
        self.output_dir = Path(output_dir)
        self.images_dir = self.output_dir / "images"
        self.metadata_path = self.output_dir / "metadata.csv"
        
        # Create directories
        self.output_dir.mkdir(exist_ok=True)
        self.images_dir.mkdir(exist_ok=True)
        
        # Dataset configurations
        self.datasets = [
            {
                "name": "nih-chest-xrays/sample",
                "category": "chest",
                "url": "https://www.kaggle.com/datasets/nih-chest-xrays/sample"
            },
            {
                "name": "bmadushanirodrigo/fracture-multi-region-x-ray-data",
                "category": "fracture",
                "url": "https://www.kaggle.com/datasets/bmadushanirodrigo/fracture-multi-region-x-ray-data"
            },
            {
                "name": "tawsifurrahman/tuberculosis-tb-chest-xray-dataset",
                "category": "tuberculosis",
                "url": "https://www.kaggle.com/datasets/tawsifurrahman/tuberculosis-tb-chest-xray-dataset"
            },
            {
                "name": "imtkaggleteam/dental-radiography",
                "category": "dental",
                "url": "https://www.kaggle.com/datasets/imtkaggleteam/dental-radiography"
            },
            {
                "name": "vuppalaadithyasairam/bone-fracture-detection-using-xrays",
                "category": "bone",
                "url": "https://www.kaggle.com/datasets/vuppalaadithyasairam/bone-fracture-detection-using-xrays"
            },
            {
                "name": "felipekitamura/unifesp-xray-bodypart-classification",
                "category": "body_part",
                "url": "https://www.kaggle.com/datasets/felipekitamura/unifesp-xray-bodypart-classification"
            }
        ]

    def _find_cached_dataset_path(self, dataset_name):
        """Return latest cached dataset path if available."""
        try:
            parts = dataset_name.split("/")
            if len(parts) != 2:
                return None
            owner, dataset = parts
            base = Path.home() / ".cache" / "kagglehub" / "datasets" / owner / dataset / "versions"
            if not base.exists():
                return None
            versions = sorted([p for p in base.iterdir() if p.is_dir()], key=lambda p: p.name)
            return versions[-1] if versions else None
        except Exception:
            return None

    def _save_metadata(self, metadata_records, total_images):
        if not metadata_records:
            return
        df = pd.DataFrame(metadata_records, columns=["image_name", "category", "source_url"])
        df.to_csv(self.metadata_path, index=False)
        print(f"\nMetadata saved: {self.metadata_path}")
        print(f"Total images: {total_images}")
        return df

    def _clear_existing_data(self):
        if self.images_dir.exists():
            shutil.rmtree(self.images_dir, ignore_errors=True)
        self.images_dir.mkdir(exist_ok=True)
        if self.metadata_path.exists():
            self.metadata_path.unlink(missing_ok=True)

    def rebuild_metadata_from_cache(self):
        """
        Rebuild metadata.csv from cached KaggleHub datasets without re-downloading.
        """
        print("=" * 80)
        print("REBUILDING METADATA FROM LOCAL KAGGLE CACHE")
        print("=" * 80)

        self._clear_existing_data()

        metadata_records = []
        total_images = 0

        for dataset_info in self.datasets:
            dataset_name = dataset_info["name"]
            category = self._normalize_category(dataset_info["category"])
            source_url = dataset_info["url"]

            cached_path = self._find_cached_dataset_path(dataset_name)
            if not cached_path:
                print(f"   Skipping (not cached): {dataset_name}")
                continue

            print(f"\nUsing cached dataset: {dataset_name}")
            print(f"   Category: {category}")

            image_count = self._process_dataset(
                cached_path,
                category,
                dataset_name,
                source_url,
                metadata_records
            )
            total_images += image_count
            print(f"   Processed {image_count} images")
            self._save_metadata(metadata_records, total_images)

        if metadata_records:
            df = self._save_metadata(metadata_records, total_images)
            if df is not None:
                print("\n" + "=" * 80)
                print("DATASET SUMMARY")
                print("=" * 80)
                print(df.groupby('category').size())
                print(f"\nTotal: {len(df)} images")

        return total_images

    def _normalize_category(self, category):
        if category is None:
            return ""
        value = str(category).strip().lower()
        value = re.sub(r"[\s\-\/]+", "_", value)
        value = value.replace("__", "_")
        aliases = {
            "tb": "tuberculosis",
            "tuberculosis_tb": "tuberculosis",
            "tuberculosis(t_b)": "tuberculosis",
            "tuberculosis(t_b_)": "tuberculosis",
            "tuberculosis(t_b)": "tuberculosis",
            "bodypart": "body_part",
            "body_parts": "body_part",
            "body_part": "body_part",
            "bone_fracture": "bone",
            "bone_fractures": "bone",
        }
        return aliases.get(value, value)

    def _dataset_slug(self, dataset_name):
        return re.sub(r"[^a-z0-9_]+", "_", dataset_name.lower().replace("/", "_"))

    def _make_image_name(self, category, dataset_slug, file_path):
        file_id = hashlib.md5(str(file_path).encode("utf-8"), usedforsecurity=False).hexdigest()[:12]
        return f"{category}_{dataset_slug}_{file_id}{file_path.suffix.lower()}"
        
    def download_datasets(self):
        """
        Download all datasets using KaggleHub
        """
        print("=" * 80)
        print("DOWNLOADING X-RAY DATASETS FROM KAGGLE")
        print("=" * 80)
        
        metadata_records = []
        total_images = 0
        
        for dataset_info in self.datasets:
            dataset_name = dataset_info["name"]
            category = self._normalize_category(dataset_info["category"])
            source_url = dataset_info["url"]
            
            print(f"\nDownloading: {dataset_name}")
            print(f"   Category: {category}")
            
            # Try cached dataset first
            cached_path = self._find_cached_dataset_path(dataset_name)
            if cached_path:
                download_path = cached_path
                print(f"   Using cached dataset: {download_path}")
            else:
                try:
                    # Download dataset
                    download_path = kagglehub.dataset_download(dataset_name)  # type: ignore
                    print(f"   Downloaded to: {download_path}")
                except Exception as e:
                    print(f"   WARNING: Primary download failed: {str(e)}")
                    # Clear cached dataset on bad zip to allow retry
                    if "BadZipFile" in str(e) or "Bad magic number" in str(e):
                        try:
                            parts = dataset_name.split("/")
                            if len(parts) == 2:
                                owner, dataset = parts
                                cache_root = Path.home() / ".cache" / "kagglehub" / "datasets" / owner / dataset
                                if cache_root.exists():
                                    shutil.rmtree(cache_root, ignore_errors=True)
                                    print("   Cleared cached dataset to retry.")
                        except Exception:
                            pass
                    print(f"   Retrying with dataset handle: {dataset_name}")
                    try:
                        download_path = kagglehub.dataset_download(dataset_name)  # type: ignore
                        print(f"   Downloaded to: {download_path}")
                    except Exception as e2:
                        # If download failed, fall back to any cached version
                        cached_path = self._find_cached_dataset_path(dataset_name)
                        if cached_path:
                            download_path = cached_path
                            print(f"   Using cached dataset after failure: {download_path}")
                        else:
                            print(f"   Error downloading {dataset_name}: {str(e2)}")
                            continue

            try:
                # Find and copy image files
                image_count = self._process_dataset(
                    download_path,
                    category,
                    dataset_name,
                    source_url,
                    metadata_records
                )

                total_images += image_count
                print(f"   Processed {image_count} images")
                # Save progress after each dataset
                self._save_metadata(metadata_records, total_images)
            except KeyboardInterrupt:
                print("   Processing interrupted by user. Saving metadata collected so far...")
                self._save_metadata(metadata_records, total_images)
                break
        
        # Create metadata CSV
        if metadata_records:
            df = self._save_metadata(metadata_records, total_images)
            if df is not None:
                # Display summary
                print("\n" + "=" * 80)
                print("DATASET SUMMARY")
                print("=" * 80)
                print(df.groupby('category').size())
                print(f"\nTotal: {len(df)} images")
                
                if total_images < 500:
                    print(f"\nWARNING: Only {total_images} images downloaded (minimum: 500)")
                else:
                    print(f"\nRequirement met: {total_images} >= 500 images")

                category_count = df['category'].nunique()
                if category_count < 5:
                    print(f"\nWARNING: Only {category_count} categories found (minimum: 5)")
                else:
                    print(f"\nRequirement met: {category_count} >= 5 categories")
        
        return total_images
    
    def _process_dataset(self, download_path, category, dataset_name, source_url, metadata_records):
        """
        Process downloaded dataset and copy images
        """
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.dcm'}
        image_count = 0
        dataset_slug = self._dataset_slug(dataset_name)
        
        # Walk through downloaded directory
        for root, dirs, files in os.walk(download_path):
            for file in files:
                file_path = Path(root) / file
                
                # Check if it's an image
                if file_path.suffix.lower() in image_extensions:
                    try:
                        normalized_category = self._normalize_category(category)
                        if not normalized_category:
                            continue

                        # Create unique filename per dataset and file path
                        new_filename = self._make_image_name(normalized_category, dataset_slug, file_path)
                        destination = self.images_dir / new_filename

                        # Copy image if not already present
                        if not destination.exists():
                            shutil.copy2(file_path, destination)

                        # Add to metadata
                        metadata_records.append({
                            'image_name': new_filename,
                            'source_url': source_url,
                            'category': normalized_category,
                        })

                        image_count += 1

                    except Exception as e:
                        print(f"      Error copying {file}: {str(e)}")
        
        return image_count
    
    def load_metadata(self):
        """
        Load metadata CSV
        """
        if self.metadata_path.exists():
            return pd.read_csv(self.metadata_path)
        else:
            raise FileNotFoundError("Metadata file not found. Run download_datasets() first.")
    
    def get_image_path(self, image_name):
        """
        Get full path for an image
        """
        return self.images_dir / image_name


def main():
    """
    Main execution for data loading
    """
    print("\n" + "="*80)
    print(" X-RAY IMAGE SEARCH - DATA LOADER")
    print("="*80 + "\n")
    
    loader = XRayDataLoader()
    
    # Check if data already exists
    if loader.metadata_path.exists():
        df = loader.load_metadata()
        category_count = df['category'].nunique() if 'category' in df.columns else 0
        print(f"\nExisting data: {len(df)} images")
        if 'category' in df.columns:
            print(df.groupby('category').size())

        if category_count >= 5:
            print("Metadata already meets category requirements. Skipping rebuild.")
            return

        print("\nMetadata has fewer than 5 categories. Rebuilding from cache...")
        loader.rebuild_metadata_from_cache()
        return
    
    # Download datasets
    total_images = loader.download_datasets()
    
    print("\nData loading complete!")
    print(f"Images stored in: {loader.images_dir}")
    print(f"Metadata stored in: {loader.metadata_path}")


if __name__ == "__main__":
    main()
