import os
import json
from pypdf import PdfReader

def ingest_pdf(pdf_path, cache_dir=".rag_cache"):
    print(f"Starting ingestion of PDF: {pdf_path}")
    pages_dir = os.path.join(cache_dir, "pages")
    images_dir = os.path.join(cache_dir, "images")
    os.makedirs(pages_dir, exist_ok=True)
    os.makedirs(images_dir, exist_ok=True)

    reader = PdfReader(pdf_path)
    metadata = {
        "pdf_name": os.path.basename(pdf_path),
        "page_count": len(reader.pages),
        "pages": []
    }

    total_images_extracted = 0

    for page_num in range(len(reader.pages)):
        page_idx = page_num + 1
        page = reader.pages[page_num]
        print(f"Processing page {page_idx}/{len(reader.pages)}...")

        # 1. Extract text
        text = page.extract_text() or ""

        # 2. Extract embedded images
        extracted_images = []
        try:
            images = page.images
            for img_idx, img in enumerate(images):
                # Clean up image name
                raw_name = img.name
                ext = "png"
                if "." in raw_name:
                    parts = raw_name.split(".")
                    raw_name = "".join(parts[:-1])
                    ext = parts[-1]
                
                # Make sure ext is clean and lowercase
                ext = ext.lower()
                if ext not in ["png", "jpg", "jpeg", "gif", "bmp"]:
                    ext = "png"

                # Define image filename and path
                img_filename = f"page_{page_idx}_img_{img_idx + 1}_{raw_name}.{ext}"
                img_path = os.path.join(images_dir, img_filename)
                
                # Save the image raw data
                with open(img_path, "wb") as f:
                    f.write(img.data)
                
                total_images_extracted += 1
                
                extracted_images.append({
                    "image_index": img_idx + 1,
                    "name": img.name,
                    "path": os.path.relpath(img_path, cache_dir),
                    "filename": img_filename
                })
        except Exception as e:
            print(f"  Warning: failed to extract images from page {page_idx}: {e}")

        metadata["pages"].append({
            "page_number": page_idx,
            "text": text,
            "images": extracted_images
        })

    metadata_path = os.path.join(cache_dir, "metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"Ingestion complete. Metadata written to {metadata_path}")
    print(f"Total pages: {len(reader.pages)}")
    print(f"Total images extracted: {total_images_extracted}")

if __name__ == "__main__":
    pdf_path = "b-26-03000-pt-lt100-v11e.pdf"
    if not os.path.exists(pdf_path):
        print(f"Error: {pdf_path} not found.")
    else:
        ingest_pdf(pdf_path)
