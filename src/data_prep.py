import os

def load_iam_annotations(data_dir):
    """
    Reads the lines.txt file and returns a list of dictionaries,
    each containing the image path and its transcription.
    """
    annotations_file = os.path.join(data_dir, "iam", "ascii", "lines.txt")
    
    lines_dir = os.path.join(data_dir, "iam", "lines")
    
    annotations = []
    
    print(f"Reading annotations from: {annotations_file}")

    with open(annotations_file, "r") as f:
        for line in f:
            if line.startswith("#"):
                continue
            
            parts = line.strip().split()
            
            image_id = parts[0]
            
            transcription_result = parts[1]
            
            if transcription_result == "ok":
                
                transcribed_text = " ".join(parts[8:])
                
                image_id_parts = image_id.split("-")
                folder1 = image_id_parts[0]
                folder2 = f"{image_id_parts[0]}-{image_id_parts[1]}"
                image_filename = f"{image_id}.png"
                
                image_path = os.path.join(lines_dir, folder1, folder2, image_filename)
                
                # Add the data to our list
                annotations.append({
                    "path": image_path,
                    "text": transcribed_text
                })

    return annotations

if __name__ == "__main__":
    DATA_DIR = "./data"
    
    iam_data = load_iam_annotations(DATA_DIR)
    
    if iam_data:
        print(f"\nSuccessfully loaded {len(iam_data)} annotations.")
        print("Here are the first 3 entries:")
        for entry in iam_data[:3]:
            print(f"  Image Path: {entry['path']}")
            print(f"  Transcription: {entry['text']}")
            # Check if the image file actually exists
            print(f"  File Exists: {'Yes' if os.path.exists(entry['path']) else 'No'}")
            print("-" * 20)
    else:
        print("No annotations were loaded. Please check the path to your dataset.")