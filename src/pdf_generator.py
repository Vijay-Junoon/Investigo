import os
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.pdfgen import canvas
from models.state import State

class NumberedCanvas(canvas.Canvas):
    """
    A canvas that enables dynamic two-pass page numbering.
    Also draws a consistent header and footer on all pages except the cover page.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        # We skip headers and footers on the cover page
        if self._pageNumber == 1:
            return
            
        self.saveState()
        
        # Colors
        navy = colors.HexColor('#0f172a')
        border_grey = colors.HexColor('#e2e8f0')
        text_grey = colors.HexColor('#64748b')
        
        # 0.75 margin is 54 points. Page width is 612, height is 792.
        # Header (Y = 750)
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(navy)
        self.drawString(54, 752, "AI RESEARCH AGENT SUMMARY REPORT")
        
        self.setFont("Helvetica", 8)
        self.setFillColor(text_grey)
        self.drawRightString(558, 752, datetime.datetime.now().strftime("%Y-%m-%d"))
        
        self.setStrokeColor(border_grey)
        self.setLineWidth(0.5)
        self.line(54, 745, 558, 745)
        
        # Footer (Y = 40)
        self.line(54, 52, 558, 52)
        
        self.drawString(54, 38, "Confidential - For Personal Research Use Only")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 38, page_text)
        
        self.restoreState()

def generate_pdf(state: State, filepath: str):
    """
    Generates a high-quality PDF report using ReportLab based on the research state.
    """
    # 54pt margin = 0.75in. Page size letter = 612 x 792
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=68,
        bottomMargin=68
    )
    
    # Theme Palette
    c_primary = colors.HexColor('#1e1b4b')  # Indigo / Deep navy
    c_secondary = colors.HexColor('#4f46e5') # Bright Indigo
    c_text = colors.HexColor('#1e293b')      # Slate dark text
    c_muted = colors.HexColor('#64748b')     # Slate gray
    
    # Styles
    base_styles = getSampleStyleSheet()
    
    styles = {
        'CoverTitle': ParagraphStyle(
            'CoverTitle',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=28,
            leading=34,
            textColor=c_primary,
            spaceAfter=15
        ),
        'CoverSubtitle': ParagraphStyle(
            'CoverSubtitle',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=12,
            leading=18,
            textColor=c_muted,
            spaceAfter=40
        ),
        'CoverMeta': ParagraphStyle(
            'CoverMeta',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=14,
            textColor=c_text
        ),
        'SectionH1': ParagraphStyle(
            'SectionH1',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=18,
            leading=22,
            textColor=c_primary,
            spaceBefore=15,
            spaceAfter=10,
            keepWithNext=True
        ),
        'SectionH2': ParagraphStyle(
            'SectionH2',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=13,
            leading=17,
            textColor=c_secondary,
            spaceBefore=12,
            spaceAfter=6,
            keepWithNext=True
        ),
        'Body': ParagraphStyle(
            'Body',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=13.5,
            textColor=c_text,
            spaceAfter=8
        ),
        'Bullet': ParagraphStyle(
            'Bullet',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=13,
            textColor=c_text,
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=4
        ),
        'Citation': ParagraphStyle(
            'Citation',
            parent=base_styles['Normal'],
            fontName='Helvetica-Oblique',
            fontSize=8,
            leading=11,
            textColor=c_secondary,
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=3
        ),
        'CalloutText': ParagraphStyle(
            'CalloutText',
            parent=base_styles['Normal'],
            fontName='Helvetica-Oblique',
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor('#334155')
        )
    }
    
    story = []
    
    # ---------------- COVER PAGE ----------------
    story.append(Spacer(1, 100))
    
    # Decorative colored horizontal bar
    banner = Table([['']], colWidths=[504], rowHeights=[6])
    banner.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_secondary),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(banner)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph(f"Research Dossier:<br/>{state.query}", styles['CoverTitle']))
    story.append(Paragraph("A comprehensive synthesis compiled by the Agentic Search & Synthesizer Pipeline.", styles['CoverSubtitle']))
    
    story.append(Spacer(1, 150))
    
    meta_data = [
        [Paragraph(f"<b>Query:</b> {state.query}", styles['CoverMeta'])],
        [Paragraph(f"<b>Date:</b> {datetime.datetime.now().strftime('%B %d, %Y')}", styles['CoverMeta'])],
        [Paragraph("<b>Status:</b> Research Compiled Successfully", styles['CoverMeta'])],
        [Paragraph("<b>Framework:</b> Antigravity AI Agent Engine", styles['CoverMeta'])],
    ]
    meta_table = Table(meta_data, colWidths=[400])
    meta_table.setStyle(TableStyle([
        ('LINELEFT', (0,0), (0,-1), 2.0, c_primary),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(meta_table)
    story.append(PageBreak())
    
    # ---------------- PAGE 2: EXECUTIVE SUMMARY & RESEARCH PLAN ----------------
    story.append(Paragraph("Executive Overview", styles['SectionH1']))
    story.append(Spacer(1, 5))
    
    intro_p1 = (
        f"This dossier presents consolidated research findings regarding <b>{state.query}</b>. "
        f"The content was generated by decomposing the query into {len(state.tasks)} discrete sub-investigations, "
        f"performing multi-threaded parallel web searches, filtering source materials for authenticity and score thresholding, "
        f"and generating target summaries via specialized LLM normalizer agents."
    )
    story.append(Paragraph(intro_p1, styles['Body']))
    
    # Show research topics planned
    story.append(Paragraph("Research Agenda (Investigation Plan)", styles['SectionH2']))
    for i, t in enumerate(state.tasks):
        story.append(Paragraph(f"<b>{i+1}.</b> {t}", styles['Bullet']))
        
    story.append(Spacer(1, 15))
    
    # ---------------- PAGE 3+: TOPIC SECTIONS ----------------
    story.append(Paragraph("Synthesized Findings by Topic", styles['SectionH1']))
    story.append(Spacer(1, 10))
    
    for idx, norm in enumerate(state.normalized_evidence):
        topic_story = []
        topic_story.append(Paragraph(f"{idx+1}. {norm.task}", styles['SectionH2']))
        
        # Summary styled as a callout block
        summary_p = Paragraph(norm.summary, styles['CalloutText'])
        callout_table = Table([[summary_p]], colWidths=[490])
        callout_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('LINELEFT', (0,0), (0,-1), 3.0, c_secondary),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 12),
            ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ]))
        topic_story.append(callout_table)
        topic_story.append(Spacer(1, 6))
        
        # Key Points
        if norm.keypoints:
            topic_story.append(Paragraph("<b>Key Takeaways:</b>", styles['Body']))
            for kp in norm.keypoints:
                topic_story.append(Paragraph(f"• {kp}", styles['Bullet']))
                
        # Citations
        topic_ev = [ev for ev in state.evidence if ev.task == norm.task]
        if topic_ev:
            topic_story.append(Spacer(1, 4))
            topic_story.append(Paragraph("<b>Verified Sources:</b>", styles['Body']))
            for ev in topic_ev[:3]: # top 3 references
                source_html = f"• <font color='#4f46e5'><a href='{ev.url}'><u>{ev.title}</u></a></font> (Score: {ev.score:.2f})"
                topic_story.append(Paragraph(source_html, styles['Citation']))
                
        topic_story.append(Spacer(1, 15))
        
        # Keep each topic together so it doesn't break awkwardly across pages
        story.append(KeepTogether(topic_story))
        
    # Build Document
    doc.build(story, canvasmaker=NumberedCanvas)
