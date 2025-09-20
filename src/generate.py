import tensorflow as tf
from PIL import Image
import numpy as np
import os
import shutil
from tkinter import Tk
from tkinter.filedialog import askopenfilename # Import for the file dialog

from model import build_generator
from render_text import render_text_to_image, create_a4_page_from_text, IMG_WIDTH


CHECKPOINT_DIR = './outputs/checkpoints'
OUTPUT_DIR = './outputs/samples'
FONTS_DIR = './fonts'

USE_FALLBACK = True

def generate_image_with_gan(generator, text_prompt):
    """Generates a handwritten image using your trained GAN model."""
    input_image = render_text_to_image(text_prompt, IMG_WIDTH, 64)
    input_image_tf = tf.constant(np.array(input_image), dtype=tf.float32)
    input_image_tf = tf.expand_dims(input_image_tf, axis=-1)
    input_image_tf = tf.repeat(input_image_tf, 3, axis=-1)
    input_image_tf = tf.expand_dims(input_image_tf, axis=0)
    input_image_tf = (input_image_tf / 127.5) - 1
    prediction = generator(input_image_tf, training=False)
    predicted_image_array = (prediction[0] * 0.5 + 0.5) * 255
    predicted_image_array = predicted_image_array.numpy().astype(np.uint8)
    return Image.fromarray(predicted_image_array)

if __name__ == '__main__':
    long_text_to_generate = (
        "This project demonstrates the successful generation of synthetic handwriting. "
        "By changing the selected font file, different handwriting styles can be produced, "
        "offering a flexible and customizable output for various needs."
    )
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(FONTS_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, 'final_A4_output.png')

    if USE_FALLBACK:
        print("🚀 Using our own local font fallback generator...")

        while True: 
            available_fonts = [f for f in os.listdir(FONTS_DIR) if f.lower().endswith('.ttf')]
            
            print("\n✒️ Please select a font to use:")
            for i, font_name in enumerate(available_fonts):
                print(f"  [{i+1}] {font_name}")
            
            add_font_option = len(available_fonts) + 1
            print(f"  [{add_font_option}] Add a new font from file explorer...")

            try:
                choice = input("Enter the number of your choice: ")
                choice_index = int(choice) - 1

                if 0 <= choice_index < len(available_fonts):
                    selected_font_filename = available_fonts[choice_index]
                    selected_font_path = os.path.join(FONTS_DIR, selected_font_filename)
                    print(f"📖 Using selected font: {selected_font_filename}\n")
                    break 
                
                elif choice_index == add_font_option - 1:
                    print("...opening file explorer to select a font...")
                    Tk().withdraw()
                    font_source_path = askopenfilename(
                        title="Select a .ttf font file",
                        filetypes=[("Font Files", "*.ttf")]
                    )
                    
                    if font_source_path: # This is False if the user cancels
                        font_filename = os.path.basename(font_source_path)
                        font_dest_path = os.path.join(FONTS_DIR, font_filename)
                        print(f"Copying '{font_filename}' to '{FONTS_DIR}'...")
                        shutil.copy(font_source_path, font_dest_path)
                        print("✅ Font successfully added.")
                    else:
                        print("...cancelled. Returning to menu.")

                else:
                    print("❌ Invalid number. Please try again.")
            except ValueError:
                print("❌ That's not a valid number. Please try again.")
        
        page_image = create_a4_page_from_text(long_text_to_generate, font_path=selected_font_path)
        
        if page_image:
            page_image.save(output_path)
            print(f"✅ Fallback A4 page saved successfully to: {output_path}")

    else:
        print("🚀 Using your trained GAN model...")
        