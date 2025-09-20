import os
from tqdm import tqdm

from data_prep import load_iam_annotations
from render_text import render_text_to_image, IMG_WIDTH, IMG_HEIGHT

DATA_DIR = "./data"
OUTPUT_DIR = os.path.join(DATA_DIR, "rendered_texts")

def main():
    """
    Main function to build the dataset. It generates a typed text image
    for each handwritten line in the IAM dataset.
    """
    print("--- Starting Dataset Build Process ---")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output directory for rendered images: {OUTPUT_DIR}")
    
    annotations = load_iam_annotations(DATA_DIR)
    
    print(f"Found {len(annotations)} annotations to process.")
    print("Starting image rendering process... this may take several minutes.")
   
    for annotation in tqdm(annotations, desc="Rendering Images"):
        cleaned_text = annotation['text'].replace('|', ' ')
        
        base_filename = os.path.basename(annotation['path'])

        save_path = os.path.join(OUTPUT_DIR, base_filename)
        
        rendered_image = render_text_to_image(cleaned_text, IMG_WIDTH, IMG_HEIGHT)
     
        rendered_image.save(save_path)
        
    print("\n--- Dataset Build Process Complete ---")
    print(f"Successfully generated {len(annotations)} rendered text images.")
    print(f"You can find them in the '{OUTPUT_DIR}' folder.")


if __name__ == "__main__":
    main()