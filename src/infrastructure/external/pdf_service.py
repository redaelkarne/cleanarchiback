"""PDF generation service"""
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.units import cm, inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime
import httpx


class NumberedCanvas(canvas.Canvas):
    """Custom canvas for adding page numbers and footer"""
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.grey)
        # Page number
        self.drawRightString(
            letter[0] - 1*cm,
            1*cm,
            f"Page {self._pageNumber} / {page_count}"
        )
        # Footer text
        self.drawCentredString(
            letter[0] / 2,
            0.7*cm,
            "Téel Tier List - Powered by Clean Architecture"
        )


class PDFGeneratorService:
    """Service to generate sophisticated tier list PDFs"""
    
    async def generate_tier_list_pdf(
        self,
        title: str,
        tier_data: dict
    ) -> bytes:
        """
        Generate sophisticated PDF from tier list data
        
        Args:
            title: Title of the tier list
            tier_data: Dictionary with categories as keys (S, A, B, C, D)
                      and list of items as values
        
        Returns:
            PDF content as bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2.5*cm,
            bottomMargin=2.5*cm
        )
        elements = []
        
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=32,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=10,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            leading=38
        )
        
        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#7F8C8D'),
            alignment=TA_CENTER,
            spaceAfter=30,
            fontName='Helvetica-Oblique'
        )
        
        # Header with gradient-like effect
        header_data = [[Paragraph(title, title_style)]]
        header_table = Table(header_data, colWidths=[doc.width])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ECF0F1')),
            ('ROUNDEDCORNERS', [10, 10, 10, 10]),
            ('TOPPADDING', (0, 0), (-1, -1), 20),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
            ('LEFTPADDING', (0, 0), (-1, -1), 20),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
        ]))
        elements.append(header_table)
        
        # Date subtitle
        current_date = datetime.now().strftime("%d %B %Y")
        elements.append(Spacer(1, 0.3*cm))
        elements.append(Paragraph(f"Créé le {current_date}", subtitle_style))
        elements.append(Spacer(1, 0.8*cm))
        
        # Category colors with modern palette
        category_config = {
            'S': {
                'color': colors.HexColor('#E74C3C'),
                'name': 'S - Tier Légendaire',
                'text_color': colors.white
            },
            'A': {
                'color': colors.HexColor('#E67E22'),
                'name': 'A - Tier Excellent',
                'text_color': colors.white
            },
            'B': {
                'color': colors.HexColor('#F39C12'),
                'name': 'B - Tier Solide',
                'text_color': colors.white
            },
            'C': {
                'color': colors.HexColor('#27AE60'),
                'name': 'C - Tier Moyen',
                'text_color': colors.white
            },
            'D': {
                'color': colors.HexColor('#3498DB'),
                'name': 'D - Tier Faible',
                'text_color': colors.white
            }
        }
        
        # Statistics section
        total_companies = sum(len(tier_data.get(cat, [])) for cat in ['S', 'A', 'B', 'C', 'D'])
        stats_text = f"<b>Total:</b> {total_companies} entreprises classées"
        stats_style = ParagraphStyle(
            'Stats',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#34495E'),
            alignment=TA_RIGHT,
            spaceAfter=20
        )
        elements.append(Paragraph(stats_text, stats_style))
        elements.append(Spacer(1, 0.5*cm))
        
        # Download all logos first
        async with httpx.AsyncClient() as client:
            for category in ['S', 'A', 'B', 'C', 'D']:
                items = tier_data.get(category, [])
                for item in items:
                    logo_url = item.get('logo_url', '')
                    if logo_url:
                        try:
                            response = await client.get(logo_url, timeout=10.0)
                            if response.status_code == 200:
                                item['logo_data'] = response.content
                        except Exception:
                            item['logo_data'] = None
        
        # Add each tier with modern design
        for category in ['S', 'A', 'B', 'C', 'D']:
            items = tier_data.get(category, [])
            items = sorted(items, key=lambda x: x.get('position', 0))
            
            config = category_config[category]
            
            # Category header with modern design
            category_header = [[Paragraph(
                f"<b>{config['name']}</b>",
                ParagraphStyle(
                    'CategoryHeader',
                    parent=styles['Normal'],
                    fontSize=16,
                    textColor=config['text_color'],
                    leftIndent=15,
                    fontName='Helvetica-Bold'
                )
            )]]
            
            category_table = Table(category_header, colWidths=[doc.width])
            category_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), config['color']),
                ('ROUNDEDCORNERS', [8, 8, 8, 8]),
                ('TOPPADDING', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('LEFTPADDING', (0, 0), (-1, -1), 15),
                ('RIGHTPADDING', (0, 0), (-1, -1), 15),
            ]))
            elements.append(category_table)
            elements.append(Spacer(1, 0.3*cm))
            
            # Items in a nice table
            if items:
                # Create table data with logos
                table_data = []
                for idx, item in enumerate(items, 1):
                    company_name = item.get('company_name', 'Unknown')
                    logo_data = item.get('logo_data')
                    
                    # Try to add logo image
                    logo_element = None
                    if logo_data:
                        try:
                            logo_buffer = BytesIO(logo_data)
                            logo_img = Image(logo_buffer, width=1.5*cm, height=1.5*cm)
                            logo_element = logo_img
                        except Exception:
                            # If logo processing fails, use None
                            logo_element = None
                    
                    # Create row with number, logo, and company name
                    if logo_element:
                        row = [
                            Paragraph(f"<b>{idx}.</b>", ParagraphStyle('Num', parent=styles['Normal'], fontSize=11)),
                            logo_element,
                            Paragraph(company_name, ParagraphStyle('Company', parent=styles['Normal'], fontSize=11))
                        ]
                    else:
                        # Fallback to just name if logo not available
                        row = [
                            Paragraph(f"<b>{idx}.</b>", ParagraphStyle('Num', parent=styles['Normal'], fontSize=11)),
                            Paragraph("", styles['Normal']),  # Empty cell for logo
                            Paragraph(company_name, ParagraphStyle('Company', parent=styles['Normal'], fontSize=11))
                        ]
                    table_data.append(row)
                
                items_table = Table(table_data, colWidths=[1*cm, 2*cm, doc.width - 3*cm])
                items_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
                    ('ROUNDEDCORNERS', [5, 5, 5, 5]),
                    ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                    ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                    ('ALIGN', (2, 0), (2, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('LEFTPADDING', (0, 0), (-1, -1), 10),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')]),
                ]))
                elements.append(items_table)
            else:
                # Empty state
                empty_data = [[Paragraph(
                    "<i>Aucune entreprise dans cette catégorie</i>",
                    ParagraphStyle(
                        'Empty',
                        parent=styles['Normal'],
                        fontSize=10,
                        textColor=colors.HexColor('#95A5A6'),
                        alignment=TA_CENTER
                    )
                )]]
                empty_table = Table(empty_data, colWidths=[doc.width])
                empty_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8F9FA')),
                    ('ROUNDEDCORNERS', [5, 5, 5, 5]),
                    ('TOPPADDING', (0, 0), (-1, -1), 15),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
                ]))
                elements.append(empty_table)
            
            elements.append(Spacer(1, 0.8*cm))
        
        # Footer section
        elements.append(Spacer(1, 1*cm))
        footer_line = Table([['']], colWidths=[doc.width])
        footer_line.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
        ]))
        elements.append(footer_line)
        elements.append(Spacer(1, 0.3*cm))
        
        footer_text = f"""
        <para alignment="center" fontSize="9" textColor="#7F8C8D">
        <b>Téel Tier List</b><br/>
        Document généré automatiquement le {datetime.now().strftime("%d/%m/%Y à %H:%M")}<br/>
        © {datetime.now().year} Téel - Tous droits réservés
        </para>
        """
        elements.append(Paragraph(footer_text, styles['Normal']))
        
        # Build PDF with custom canvas for page numbers
        doc.build(elements, canvasmaker=NumberedCanvas)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
