from PIL import Image, ImageDraw, ImageFont
import os

FONT_PATH_TYPED = "C:/Windows/Fonts/arial.ttf"
IMG_WIDTH = 1024
IMG_HEIGHT = 64
A4_WIDTH = 2480
A4_HEIGHT = 3508

def create_a4_page_from_text(long_text, font_path, rgb_color=(0, 0, 0), background_image_path=None):
    print("Creating A4 canvas...")

    LAYOUTS = {
        "default_white": {
            "left_margin": 200,
            "right_margin": 150,
            "top_start_y": 90,
            "bottom_margin": 150,
            "vertical_offset": 8,
            "line_spacing": 30,
            "font_size": 80,
            "line_color": (180, 180, 180),
            "line_width": 3
        },
        "ruled_paper": {
            "left_margin": 480,
            "right_margin": 200,
            "top_start_y": 420,
            "bottom_margin": 200,
            "vertical_offset": 50,
            "line_spacing": 50,
            "font_size": 80
        }
    }

    layout = LAYOUTS['ruled_paper'] if background_image_path else LAYOUTS['default_white']
    
    if background_image_path and os.path.exists(background_image_path):
        canvas = Image.open(background_image_path).convert('RGB')
        if canvas.size != (A4_WIDTH, A4_HEIGHT):
            canvas = canvas.resize((A4_WIDTH, A4_HEIGHT), Image.Resampling.LANCZOS)
        print(f"  > Using background image layout: {background_image_path}")
        draw_additional_lines = False 
    else:
        canvas = Image.new('RGB', (A4_WIDTH, A4_HEIGHT), 'white')
        print("  > Using default white page layout.")
        draw_additional_lines = True

    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(font_path, layout['font_size'])
    except IOError:
        print(f"❌ Error: Handwriting font not found at {font_path}")
        return None

    max_line_width = A4_WIDTH - layout['left_margin'] - layout['right_margin']
    
    words = long_text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        line_width = draw.textlength(test_line, font=font)
        
        if line_width <= max_line_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word
            
    if current_line:
        lines.append(current_line)
    
    line_height = layout['font_size'] + layout['line_spacing']
    
    if draw_additional_lines:
        for y in range(layout['top_start_y'], A4_HEIGHT - layout['bottom_margin'], line_height):
            draw.line([(layout['left_margin'], y), (A4_WIDTH - layout['right_margin'], y)], fill=layout['line_color'], width=layout['line_width'])

    current_y = layout['top_start_y']
    for line in lines:
        if current_y + layout['font_size'] > A4_HEIGHT - layout['bottom_margin']:
            print("  > Text reached bottom of page, stopping.")
            break
        
        draw.text((layout['left_margin'], current_y + layout['vertical_offset']), line, font=font, fill=rgb_color)
        current_y += line_height
    
    print("A4 canvas created successfully.")
    return canvas

def render_text_to_image(text, width, height, font_path=FONT_PATH_TYPED, font_size=40):
    image = Image.new('L', (width, height), color=255)
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        print(f"Error: Font not found at {font_path}. Using default font.")
        font = ImageFont.load_default()
    _, top, _, bottom = draw.textbbox((0, 0), text, font=font)
    text_height = bottom - top
    y_position = (height - text_height) / 2 - top
    draw.text((10, y_position), text, font=font, fill=0)
    return image