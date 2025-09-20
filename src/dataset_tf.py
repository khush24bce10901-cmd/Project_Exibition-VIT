import tensorflow as tf
import os

from render_text import IMG_WIDTH, IMG_HEIGHT 
BATCH_SIZE = 16
RENDERED_PATH = "./data/rendered_texts/"
HANDWRITTEN_PATH = "./data/iam/lines/"

def load_and_preprocess_image(input_path, target_path):
    """
    Loads and preprocesses a single pair of (input, target) images.
    """

    input_img = tf.io.read_file(input_path)
    target_img = tf.io.read_file(target_path)

    input_img = tf.image.decode_png(input_img, channels=3)
    target_img = tf.image.decode_png(target_img, channels=3)

    input_img = tf.image.resize(input_img, [IMG_HEIGHT, IMG_WIDTH])
    target_img = tf.image.resize(target_img, [IMG_HEIGHT, IMG_WIDTH])

    input_img = tf.cast(input_img, tf.float32)
    target_img = tf.cast(target_img, tf.float32)
    input_img = (input_img / 127.5) - 1
    target_img = (target_img / 127.5) - 1

    return input_img, target_img

def create_dataset(rendered_path, handwritten_path):
    """
    Builds the complete tf.data.Dataset pipeline.
    """
    rendered_filenames = os.listdir(rendered_path)
    
    input_paths = [os.path.join(rendered_path, fname) for fname in rendered_filenames]
 
    target_paths = []
    for fname in rendered_filenames:
        parts = fname.replace('.png', '').split('-')
        folder1 = parts[0]
        folder2 = f"{parts[0]}-{parts[1]}"
        path = os.path.join(handwritten_path, folder1, folder2, fname)
        target_paths.append(path)

    path_dataset = tf.data.Dataset.from_tensor_slices((input_paths, target_paths))

    image_dataset = path_dataset.map(load_and_preprocess_image,
                                     num_parallel_calls=tf.data.AUTOTUNE)

    
    dataset = image_dataset.shuffle(buffer_size=len(input_paths))
    dataset = dataset.batch(BATCH_SIZE)
    dataset = dataset.prefetch(buffer_size=tf.data.AUTOTUNE)
    
    return dataset

if __name__ == '__main__':
    print("--- Running Data Pipeline Verification ---")
    
    train_dataset = create_dataset(RENDERED_PATH, HANDWRITTEN_PATH)
    
    print(f"\nDataset object created: {train_dataset}")
    
    for input_batch, target_batch in train_dataset.take(1):
        print("\n--- Inspecting a Sample Batch ---")
        print(f"Input Batch Shape:  {input_batch.shape}")
        print(f"Target Batch Shape: {target_batch.shape}")
        
        # Check the range of pixel values
        print(f"Input Min Value:    {tf.reduce_min(input_batch).numpy():.2f}")
        print(f"Input Max Value:    {tf.reduce_max(input_batch).numpy():.2f}")
        print(f"Target Min Value:   {tf.reduce_min(target_batch).numpy():.2f}")
        print(f"Target Max Value:   {tf.reduce_max(target_batch).numpy():.2f}")

    print("\nVerification complete. If shapes are correct and values are in [-1, 1], the pipeline is working.")