from flask import Flask, render_template, request, jsonify
import os
import sys
import time
from fpdf import FPDF
from PIL import Image

sys.path.append('src')
from render_text import create_a4_page_from_text, A4_WIDTH

app = Flask(__name__)

FONTS_DIR = './fonts'
STATIC_DIR = './static'
GENERATED_DIR = os.path.join(STATIC_DIR, 'generated')
BACKGROUNDS_DIR = './backgrounds'
os.makedirs(GENERATED_DIR, exist_ok=True)
os.makedirs(FONTS_DIR, exist_ok=True)
os.makedirs(BACKGROUNDS_DIR, exist_ok=True)

COLOR_MAP = {
    "black": (0, 0, 0),
    "blue": (0, 0, 139),
    "red": (139, 0, 0)
}

BACKGROUND_MAP = {
    "default_white": None,
    "ruled_paper": "ruled_paper.png",
}

def stitch_images_vertically(image_paths):
    images = [Image.open(p) for p in image_paths]
    widths, heights = zip(*(i.size for i in images))
    total_height = sum(heights)
    max_width = max(widths)
    stitched_image = Image.new('RGB', (max_width, total_height), 'white')
    y_offset = 0
    for im in images:
        stitched_image.paste(im, (0, y_offset))
        y_offset += im.size[1]
    return stitched_image

@app.route('/')
def home():
    available_fonts = [f for f in os.listdir(FONTS_DIR) if f.lower().endswith('.ttf')]
    return render_template('index.html', 
                           fonts=available_fonts, 
                           colors=COLOR_MAP.keys(),
                           backgrounds=BACKGROUND_MAP.keys())

@app.route('/generate', methods=['POST'])
def generate():
    try:
        pages_data = request.get_json().get('pages')
        if not pages_data:
            return jsonify({'success': False, 'message': 'No pages provided.'}), 400

        image_paths = []
        for i, page in enumerate(pages_data):
            font_path = os.path.join(FONTS_DIR, page.get('font'))
            rgb_color = COLOR_MAP.get(page.get('color'), (0, 0, 0))
            selected_background_key = page.get('background', 'default_white')
            
            background_image_path = None
            if BACKGROUND_MAP.get(selected_background_key):
                background_image_path = os.path.join(BACKGROUNDS_DIR, BACKGROUND_MAP[selected_background_key])

            page_image = create_a4_page_from_text(
                page.get('text'), 
                font_path=font_path, 
                rgb_color=rgb_color,
                background_image_path=background_image_path
            )
            
            temp_image_path = os.path.join(GENERATED_DIR, f"temp_page_{i}.png")
            page_image.save(temp_image_path)
            image_paths.append(temp_image_path)

        timestamp = int(time.time())
        
        pdf = FPDF(orientation='P', unit='pt', format='A4')
        pdf_w, pdf_h = pdf.w, pdf.h
        for image_path in image_paths:
            pdf.add_page()
            pdf.image(image_path, x=0, y=0, w=pdf_w)
        pdf_filename = f"handwriting_{timestamp}.pdf"
        pdf_output_path = os.path.join(GENERATED_DIR, pdf_filename)
        pdf.output(pdf_output_path)
        
        stitched_image = stitch_images_vertically(image_paths)
        png_filename = f"handwriting_{timestamp}.png"
        png_output_path = os.path.join(GENERATED_DIR, png_filename)
        stitched_image.save(png_output_path)

        for image_path in image_paths:
            os.remove(image_path)

        return jsonify({
            'success': True,
            'pdf_url': f'/static/generated/{pdf_filename}',
            'png_url': f'/static/generated/{png_filename}',
            'preview_image_url': f'/static/generated/{png_filename}'
        })

    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({'success': False, 'message': 'An internal server error occurred.'}), 500

if __name__ == '__main__':
    app.run(debug=True)