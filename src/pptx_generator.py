from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from models.state import State

def generate_pptx(state: State, filepath: str):
    """
    Generates a high-quality PowerPoint presentation using python-pptx
    based on the state's presentation slides.
    """
    print(f"PPTX Generator: Compiling slides to {filepath}...")
    prs = Presentation()
    
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Color palette
    c_bg = RGBColor(10, 10, 10)         # Void black (#0A0A0A)
    c_card = RGBColor(22, 22, 22)       # Dark surface (#161616)
    c_primary = RGBColor(45, 212, 191)  # Teal (#2dd4bf)
    c_white = RGBColor(255, 255, 255)   # White
    c_text = RGBColor(186, 202, 197)    # Slate grey (#bacac5)
    c_accent = RGBColor(20, 184, 166)   # Secondary teal (#14b8a6)
    
    blank_layout = prs.slide_layouts[6] # Blank slide
    
    for idx, slide_data in enumerate(state.presentation):
        slide = prs.slides.add_slide(blank_layout)
        
        # Set solid dark background
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = c_bg
        
        layout = slide_data.layout.lower()
        
        # Draw Slide Page Number in corner (except title slide)
        if layout != "title" and idx > 0:
            txBox = slide.shapes.add_textbox(Inches(12.0), Inches(6.8), Inches(1.0), Inches(0.5))
            tf = txBox.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = f"{idx + 1}"
            p.font.name = "Arial"
            p.font.size = Pt(10)
            p.font.color.rgb = c_accent
            p.alignment = PP_ALIGN.RIGHT
            
        if layout == "title":
            # --- TITLE LAYOUT ---
            # Accent horizontal top line
            line_shape = slide.shapes.add_shape(
                1, # rectangle shape type
                Inches(1.0), Inches(1.5), Inches(11.333), Inches(0.08)
            )
            line_shape.fill.solid()
            line_shape.fill.fore_color.rgb = c_primary
            line_shape.line.color.rgb = c_primary
            
            # Title Text Box
            title_box = slide.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.333), Inches(2.0))
            tf = title_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = slide_data.title
            p.font.name = "Arial"
            p.font.bold = True
            p.font.size = Pt(46)
            p.font.color.rgb = c_white
            p.alignment = PP_ALIGN.LEFT
            
            # Subtitle Text Box
            sub_box = slide.shapes.add_textbox(Inches(1.0), Inches(4.3), Inches(11.333), Inches(1.5))
            tf_sub = sub_box.text_frame
            tf_sub.word_wrap = True
            p_sub = tf_sub.paragraphs[0]
            if len(slide_data.content) > 0:
                p_sub.text = slide_data.content[0]
                if len(slide_data.content) > 1:
                    p_sub.text += "\n" + "\n".join(slide_data.content[1:])
            else:
                p_sub.text = "Research Dossier Presentation"
            p_sub.font.name = "Arial"
            p_sub.font.size = Pt(18)
            p_sub.font.color.rgb = c_text
            p_sub.alignment = PP_ALIGN.LEFT
            
        elif layout == "conclusion":
            # --- CONCLUSION LAYOUT ---
            # Centered summary statement card
            card_shape = slide.shapes.add_shape(
                1, Inches(2.0), Inches(2.0), Inches(9.333), Inches(3.5)
            )
            card_shape.fill.solid()
            card_shape.fill.fore_color.rgb = c_card
            card_shape.line.color.rgb = c_primary
            card_shape.line.width = Pt(1.5)
            
            # Title inside card
            title_box = slide.shapes.add_textbox(Inches(2.2), Inches(2.3), Inches(8.933), Inches(1.0))
            tf = title_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = slide_data.title
            p.font.name = "Arial"
            p.font.bold = True
            p.font.size = Pt(36)
            p.font.color.rgb = c_primary
            p.alignment = PP_ALIGN.CENTER
            
            # Bullets/text inside card
            bullets_box = slide.shapes.add_textbox(Inches(2.5), Inches(3.4), Inches(8.333), Inches(1.8))
            tf_b = bullets_box.text_frame
            tf_b.word_wrap = True
            for b_idx, bullet in enumerate(slide_data.content):
                p_b = tf_b.add_paragraph() if b_idx > 0 else tf_b.paragraphs[0]
                p_b.text = "• " + bullet
                p_b.font.name = "Arial"
                p_b.font.size = Pt(16)
                p_b.font.color.rgb = c_text
                p_b.space_after = Pt(10)
                p_b.alignment = PP_ALIGN.CENTER
                
        elif layout == "split":
            # --- SPLIT LAYOUT (2 Columns) ---
            # Slide Header
            title_box = slide.shapes.add_textbox(Inches(1.0), Inches(0.6), Inches(11.333), Inches(1.0))
            tf = title_box.text_frame
            p = tf.paragraphs[0]
            p.text = slide_data.title
            p.font.name = "Arial"
            p.font.bold = True
            p.font.size = Pt(32)
            p.font.color.rgb = c_primary
            
            # Accent bottom line
            line_shape = slide.shapes.add_shape(
                1, Inches(1.0), Inches(1.5), Inches(11.333), Inches(0.02)
            )
            line_shape.fill.solid()
            line_shape.fill.fore_color.rgb = RGBColor(50, 50, 50)
            line_shape.line.color.rgb = RGBColor(50, 50, 50)
            
            # Split items into left and right columns
            mid = (len(slide_data.content) + 1) // 2
            left_bullets = slide_data.content[:mid]
            right_bullets = slide_data.content[mid:]
            
            # Left column text box
            col1_box = slide.shapes.add_textbox(Inches(1.0), Inches(1.9), Inches(5.3), Inches(4.5))
            tf_col1 = col1_box.text_frame
            tf_col1.word_wrap = True
            for b_idx, bullet in enumerate(left_bullets):
                p_b = tf_col1.add_paragraph() if b_idx > 0 else tf_col1.paragraphs[0]
                p_b.text = "• " + bullet
                p_b.font.name = "Arial"
                p_b.font.size = Pt(16)
                p_b.font.color.rgb = c_text
                p_b.space_after = Pt(15)
                
            # Right column text box
            col2_box = slide.shapes.add_textbox(Inches(7.033), Inches(1.9), Inches(5.3), Inches(4.5))
            tf_col2 = col2_box.text_frame
            tf_col2.word_wrap = True
            for b_idx, bullet in enumerate(right_bullets):
                p_b = tf_col2.add_paragraph() if b_idx > 0 else tf_col2.paragraphs[0]
                p_b.text = "• " + bullet
                p_b.font.name = "Arial"
                p_b.font.size = Pt(16)
                p_b.font.color.rgb = c_text
                p_b.space_after = Pt(15)
                
        elif layout == "highlights":
            # --- HIGHLIGHTS LAYOUT (Dashboard Grid Cards) ---
            # Slide Header
            title_box = slide.shapes.add_textbox(Inches(1.0), Inches(0.6), Inches(11.333), Inches(1.0))
            tf = title_box.text_frame
            p = tf.paragraphs[0]
            p.text = slide_data.title
            p.font.name = "Arial"
            p.font.bold = True
            p.font.size = Pt(32)
            p.font.color.rgb = c_primary
            
            # Accent bottom line
            line_shape = slide.shapes.add_shape(
                1, Inches(1.0), Inches(1.5), Inches(11.333), Inches(0.02)
            )
            line_shape.fill.solid()
            line_shape.fill.fore_color.rgb = RGBColor(50, 50, 50)
            line_shape.line.color.rgb = RGBColor(50, 50, 50)
            
            # Draw cards side-by-side
            num_cards = min(len(slide_data.content), 3)
            if num_cards > 0:
                card_width = Inches(3.5)
                card_gap = Inches(0.4)
                # Compute total width to center the cards
                total_cards_width = (card_width * num_cards) + (card_gap * (num_cards - 1))
                start_x = (Inches(13.333) - total_cards_width) / 2
                
                for c_idx in range(num_cards):
                    cx = start_x + (c_idx * (card_width + card_gap))
                    cy = Inches(2.2)
                    ch = Inches(3.8)
                    
                    # Background Card shape
                    card = slide.shapes.add_shape(1, cx, cy, card_width, ch)
                    card.fill.solid()
                    card.fill.fore_color.rgb = c_card
                    card.line.color.rgb = c_accent
                    card.line.width = Pt(1.0)
                    
                    # Text box inside card
                    inner_box = slide.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.3), card_width - Inches(0.4), ch - Inches(0.6))
                    tf_inner = inner_box.text_frame
                    tf_inner.word_wrap = True
                    
                    # Highlight Title (First 3 words or Subtopic text)
                    bullet_text = slide_data.content[c_idx]
                    words = bullet_text.split()
                    highlight_header = " ".join(words[:3]) + "..." if len(words) > 3 else bullet_text
                    
                    p_h = tf_inner.paragraphs[0]
                    p_h.text = highlight_header
                    p_h.font.name = "Arial"
                    p_h.font.bold = True
                    p_h.font.size = Pt(18)
                    p_h.font.color.rgb = c_primary
                    p_h.space_after = Pt(12)
                    
                    # Remaining bullet text description
                    p_d = tf_inner.add_paragraph()
                    p_d.text = bullet_text
                    p_d.font.name = "Arial"
                    p_d.font.size = Pt(14)
                    p_d.font.color.rgb = c_text
                    p_d.space_before = Pt(6)
            
        else:
            # --- DEFAULT CONTENT LAYOUT ---
            # Slide Header
            title_box = slide.shapes.add_textbox(Inches(1.0), Inches(0.6), Inches(11.333), Inches(1.0))
            tf = title_box.text_frame
            p = tf.paragraphs[0]
            p.text = slide_data.title
            p.font.name = "Arial"
            p.font.bold = True
            p.font.size = Pt(32)
            p.font.color.rgb = c_primary
            
            # Accent bottom line
            line_shape = slide.shapes.add_shape(
                1, Inches(1.0), Inches(1.5), Inches(11.333), Inches(0.02)
            )
            line_shape.fill.solid()
            line_shape.fill.fore_color.rgb = RGBColor(50, 50, 50)
            line_shape.line.color.rgb = RGBColor(50, 50, 50)
            
            # Bullet list box
            list_box = slide.shapes.add_textbox(Inches(1.0), Inches(1.9), Inches(11.333), Inches(4.5))
            tf_list = list_box.text_frame
            tf_list.word_wrap = True
            for b_idx, bullet in enumerate(slide_data.content):
                p_b = tf_list.add_paragraph() if b_idx > 0 else tf_list.paragraphs[0]
                p_b.text = "• " + bullet
                p_b.font.name = "Arial"
                p_b.font.size = Pt(18)
                p_b.font.color.rgb = c_text
                p_b.space_after = Pt(16)
                
    prs.save(filepath)
    print("PPTX Generator: Slides compiled successfully.")
