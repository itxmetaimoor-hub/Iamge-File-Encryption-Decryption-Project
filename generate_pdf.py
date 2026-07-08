import sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and render total page numbers 
    and headers/footers.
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
            self.draw_page_elements(num_pages)
            super().showPage()
        super().save()

    def draw_page_elements(self, page_count):
        # Omit header and footer on the cover page (page 1)
        if self._pageNumber > 1:
            # Header
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#0f172a"))
            self.drawString(54, 750, "PROJECT REPORT: IMAGE ENCRYPTION AND DECRYPTION USING AES")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748b"))
            self.drawRightString(558, 750, "INFORMATION SECURITY")
            
            # Header separator line
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.5)
            self.line(54, 742, 558, 742)
            
            # Footer
            self.setFont("Helvetica", 8)
            self.drawString(54, 40, "Academic Presentation Documentation")
            page_text = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(558, 40, page_text)
            
            # Footer separator line
            self.line(54, 52, 558, 52)


def build_pdf(filename="AES_Image_Encryption_Project.pdf"):
    # Target printable margins: 54 points (0.75 in) left/right. 
    # Top margin is 72 points (1.0 in) to clear header which sits at Y=742.
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = colors.HexColor("#1e3a8a")  # Deep Blue
    c_accent = colors.HexColor("#0284c7")   # Cyan-Blue
    c_dark = colors.HexColor("#0f172a")     # Slate 900
    c_light = colors.HexColor("#f8fafc")    # Slate 50
    c_border = colors.HexColor("#cbd5e1")   # Slate 300

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=30,
        textColor=c_primary,
        alignment=1, # Center
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=c_accent,
        alignment=1,
        spaceAfter=40
    )

    h1_style = ParagraphStyle(
        'Header1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=c_primary,
        spaceBefore=18,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Header2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=c_dark,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=8
    )

    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#0f172a")
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#334155"),
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    story = []

    # ================= PAGE 1: COVER PAGE =================
    story.append(Spacer(1, 100))
    
    # Decorative table acting as a header banner
    banner_data = [[Paragraph("<font color='white'><b>ACADEMIC PROJECT PRESENTATION</b></font>", ParagraphStyle('Banner', parent=styles['Normal'], alignment=1, fontSize=11, fontName='Helvetica-Bold'))]]
    banner_table = Table(banner_data, colWidths=[504])
    banner_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(banner_table)
    story.append(Spacer(1, 30))

    story.append(Paragraph("Image Encryption and Decryption<br/>using AES Algorithm", title_style))
    story.append(Paragraph("A Cryptographic Demonstration &amp; Secure Storage Sandbox", subtitle_style))
    
    story.append(Spacer(1, 100))

    # Meta-details block
    meta_style_label = ParagraphStyle('MetaL', fontName='Helvetica-Bold', fontSize=10, leading=14, textColor=c_dark)
    meta_style_val = ParagraphStyle('MetaV', fontName='Helvetica', fontSize=10, leading=14, textColor=colors.HexColor("#475569"))
    
    meta_data = [
        [Paragraph("Topic:", meta_style_label), Paragraph("Symmetric Block Ciphers &amp; Binary Payload Encryption", meta_style_val)],
        [Paragraph("Algorithm:", meta_style_label), Paragraph("Advanced Encryption Standard (AES) - 128, 192, 256 bit", meta_style_val)],
        [Paragraph("Implementation:", meta_style_label), Paragraph("Python 3.14 (Flask, PyCryptodome, Pillow, HTML5/CSS)", meta_style_val)],
        [Paragraph("Presentation Date:", meta_style_label), Paragraph("June 10, 2026", meta_style_val)]
    ]
    meta_table = Table(meta_data, colWidths=[120, 384])
    meta_table.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor("#f1f5f9")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(meta_table)
    
    story.append(PageBreak())

    # ================= PAGE 2: EXECUTIVE SUMMARY & AES THEORY =================
    story.append(Paragraph("1. Executive Summary", h1_style))
    story.append(Paragraph(
        "Modern information systems rely heavily on visual media, creating a necessity to secure image transmissions over public networks. "
        "Unlike plain text, images are characterized by high data density, large file sizes, and high correlation among adjacent pixels. "
        "This project implements a complete, interactive symmetric encryption workspace utilizing the <strong>Advanced Encryption Standard (AES)</strong>. "
        "It provides a dual-interface utility: a production-ready <i>Secure Lockbox</i> for complete binary file encryption, and a <i>Visual Sandbox</i> designed "
        "to demonstrate visual information leakage in Electronic Codebook (ECB) mode compared to Chained (CBC) and Authenticated (GCM) block cipher modes.",
        body_style
    ))

    story.append(Paragraph("2. Advanced Encryption Standard (AES) Background", h1_style))
    story.append(Paragraph(
        "AES is a symmetric-key block cipher adopted by the National Institute of Standards and Technology (NIST) in 2001 to replace the aging "
        "Data Encryption Standard (DES). Originally designed by Belgian cryptographers Joan Daemen and Vincent Rijmen under the name <i>Rijndael</i>, "
        "the cipher processes fixed data block sizes of <strong>128 bits (16 bytes)</strong>. It supports key lengths of 128, 192, or 256 bits, which dictate "
        "the number of cryptographic transform rounds executed:",
        body_style
    ))

    story.append(Paragraph("&bull; <b>AES-128:</b> Requires <b>10 rounds</b> of transformation.", bullet_style))
    story.append(Paragraph("&bull; <b>AES-192:</b> Requires <b>12 rounds</b> of transformation.", bullet_style))
    story.append(Paragraph("&bull; <b>AES-256:</b> Requires <b>14 rounds</b> of transformation.", bullet_style))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("3. Core Mathematical Transformations", h1_style))
    story.append(Paragraph(
        "Within each encryption round (except the final round, which omits MixColumns), the cipher state matrix undergoes four operations:",
        body_style
    ))

    story.append(Paragraph("1. <b>SubBytes (Substitution):</b> A non-linear substitution step where each byte is replaced with another using an 8-bit lookup table (the S-box). This S-Box is constructed by combining the multiplicative inverse over the Galois Field GF(2<sup>8</sup>) with an affine transformation. This provides crucial non-linearity, defeating simple algebraic cryptanalysis.", bullet_style))
    story.append(Paragraph("2. <b>ShiftRows (Transposition):</b> A transposition step where the last three rows of the state matrix are shifted cyclically. Row 0 remains unchanged, Row 1 is shifted 1 byte left, Row 2 by 2 bytes, and Row 3 by 3 bytes. This step ensures that columns are mixed horizontally in subsequent rounds.", bullet_style))
    story.append(Paragraph("3. <b>MixColumns (Diffusion):</b> A diffusion operation where columns of the state are treated as polynomials over GF(2<sup>8</sup>) and multiplied modulo x<sup>4</sup> + 1 with a fixed matrix. This mixes columns vertically, amplifying small input changes across the block.", bullet_style))
    story.append(Paragraph("4. <b>AddRoundKey:</b> A bitwise XOR combination of the current block state with a subkey derived from the main master key. This step binds the security directly to the secrecy of the password key.", bullet_style))

    story.append(PageBreak())

    # ================= PAGE 3: BLOCK CIPHER MODES & THE ECB LEAKAGE =================
    story.append(Paragraph("4. Block Cipher Modes of Operation", h1_style))
    story.append(Paragraph(
        "Since AES only encrypts static 16-byte blocks, raw files must be split and processed using a block cipher mode. "
        "The selection of this mode is critical to overall security, particularly when dealing with structured binary data like images.",
        body_style
    ))

    # Table comparing modes
    table_hdr_style = ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9, leading=11, textColor=colors.white)
    table_cell_style = ParagraphStyle('TC', fontName='Helvetica', fontSize=8.5, leading=11, textColor=c_dark)
    
    mode_table_data = [
        [
            Paragraph("Mode", table_hdr_style), 
            Paragraph("IV/Nonce", table_hdr_style), 
            Paragraph("Security & Diffusion", table_hdr_style),
            Paragraph("Visual Output", table_hdr_style)
        ],
        [
            Paragraph("<b>ECB</b><br/>(Electronic Codebook)", table_cell_style),
            Paragraph("None", table_cell_style),
            Paragraph("<b>Weak.</b> Encrypts blocks independently. Identical inputs yield identical outputs.", table_cell_style),
            Paragraph("Leaks patterns (shapes, outlines visible).", table_cell_style)
        ],
        [
            Paragraph("<b>CBC</b><br/>(Cipher Block Chaining)", table_cell_style),
            Paragraph("Random 16-byte IV", table_cell_style),
            Paragraph("<b>Strong.</b> XORs plaintext block with previous ciphertext block. Sequential only.", table_cell_style),
            Paragraph("Uniform noise.", table_cell_style)
        ],
        [
            Paragraph("<b>CTR</b><br/>(Counter Mode)", table_cell_style),
            Paragraph("Random 8-byte nonce", table_cell_style),
            Paragraph("<b>Strong.</b> Stream-cipher simulation. Encrypts counter and XORs. Highly parallelizable.", table_cell_style),
            Paragraph("Uniform noise.", table_cell_style)
        ],
        [
            Paragraph("<b>GCM</b><br/>(Galois/Counter Mode)", table_cell_style),
            Paragraph("Random 12-byte nonce", table_cell_style),
            Paragraph("<b>Strongest.</b> Authenticated encryption (AEAD). Provides confidentiality and integrity verification.", table_cell_style),
            Paragraph("Uniform noise + integrity tag.", table_cell_style)
        ]
    ]

    mode_table = Table(mode_table_data, colWidths=[110, 80, 184, 130])
    mode_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_light]),
    ]))
    story.append(mode_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Understanding ECB Pattern Leakage (The 'ECB Penguin')", h2_style))
    story.append(Paragraph(
        "In electronic codebook (ECB) mode, blocks are processed in isolation without any initialization vector. "
        "In typical image formats, large regions of single solid colors (e.g., logos, diagrams, or cartoons) "
        "consist of contiguous repeating pixel values. When encrypted in ECB mode, these identical blocks compile "
        "into identical ciphertext blocks. The resulting image exhibits clear visual outlines and shapes of the original, "
        "defeating the core goal of confidentiality. Chained modes (CBC, GCM) solve this: the random Initialization Vector (IV) "
        "shuffles the state, ensuring that identical pixels in different parts of the image generate entirely different, "
        "randomized ciphertext blocks (resulting in clean visual noise).",
        body_style
    ))

    story.append(Paragraph("5. Cryptographic Key Derivation", h1_style))
    story.append(Paragraph(
        "Standard user-supplied passphrases lack the high entropy required for direct AES keys. "
        "To address this, our system implements <strong>PBKDF2 (Password-Based Key Derivation Function 2)</strong>. "
        "It uses <strong>HMAC-SHA256</strong> with <strong>100,000 iterations</strong> and a unique, random <strong>16-byte salt</strong>. "
        "This slows down brute-force attacks and prevents precomputed dictionary attacks (rainbow tables).",
        body_style
    ))

    story.append(PageBreak())

    # ================= PAGE 4: SYSTEM DESIGN & CODE WALKTHROUGH =================
    story.append(Paragraph("6. System Architecture and Design", h1_style))
    story.append(Paragraph(
        "The system is built as a lightweight, high-performance web application serving local cryptographic APIs:",
        body_style
    ))
    story.append(Paragraph("&bull; <b>Frontend:</b> Single-Page Application (SPA) designed using HTML5, modern glassmorphic CSS, and vanilla JS. Handles dragging files, asynchronous base64 uploads, and visual comparisons.", bullet_style))
    story.append(Paragraph("&bull; <b>Backend:</b> Python Flask server exposing secure JSON and binary streaming endpoints.", bullet_style))
    story.append(Paragraph("&bull; <b>Crypto Engine:</b> PyCryptodome library executing hardware-accelerated AES algorithms.", bullet_style))
    story.append(Paragraph("&bull; <b>Image Processing:</b> Pillow (PIL fork) for extracting, padding, and reassembling base64 pixel arrays.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("7. Key Code Implementation", h1_style))
    story.append(Paragraph("Below is the core Python logic for file encryption and pixel encryption:", body_style))

    code_snippet = """# Core Cryptographic Excerpt (encryptor.py)

def encrypt_file(file_bytes: bytes, password: str, mode_str: str, key_size: int, file_ext: str = "") -> bytes:
    mode_id, aes_mode = MODE_MAP[mode_str]
    salt = os.urandom(16)
    key = PBKDF2(password, salt, dkLen=key_size, count=100000, hmac_hash_module=SHA256)
    
    iv_or_nonce, tag, ciphertext = b"", b"", b""
    
    if aes_mode == AES.MODE_ECB:
        cipher = AES.new(key, aes_mode)
        ciphertext = cipher.encrypt(pad(file_bytes, AES.block_size))
    elif aes_mode == AES.MODE_CBC:
        iv_or_nonce = os.urandom(16)
        cipher = AES.new(key, aes_mode, iv_or_nonce)
        ciphertext = cipher.encrypt(pad(file_bytes, AES.block_size))
    elif aes_mode == AES.MODE_GCM:
        iv_or_nonce = os.urandom(12)
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        ciphertext, tag = cipher.encrypt_and_digest(file_bytes)
        
    ext_bytes = file_ext.encode('utf-8')
    ext_len = len(ext_bytes)
    
    # Build package: MAGIC | MODE_ID | KEY_SIZE | EXT_LEN | SALT_LEN | IV_LEN | TAG_LEN
    header = MAGIC_HEADER + bytes([mode_id, key_size, ext_len, len(salt), len(iv_or_nonce), len(tag)])
    return header + ext_bytes + salt + iv_or_nonce + tag + ciphertext"""

    # Wrap code block inside a single table for formatting consistency and background colors
    code_table_data = [[Paragraph(code_snippet.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style)]]
    code_table = Table(code_table_data, colWidths=[504])
    code_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f1f5f9")),
        ('GRID', (0,0), (-1,-1), 1, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(code_table)

    story.append(PageBreak())

    # ================= PAGE 5: USER GUIDE & VERIFICATION =================
    story.append(Paragraph("8. Deployment and Execution Guide", h1_style))
    story.append(Paragraph(
        "To execute the laboratory workspace on a local environment, follow these steps:",
        body_style
    ))
    
    story.append(Paragraph("1. <b>Extract Workspace:</b> Ensure Python 3.10+ is installed.", bullet_style))
    story.append(Paragraph("2. <b>Install Dependencies:</b> Run the command:<br/><code>pip install -r requirements.txt</code>", bullet_style))
    story.append(Paragraph("3. <b>Launch Flask Server:</b> Run the entrypoint:<br/><code>python app.py</code>", bullet_style))
    story.append(Paragraph("4. <b>Access Dashboard:</b> Open a modern web browser and navigate to:<br/><code>http://127.0.0.1:5000</code>", bullet_style))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("9. Verification Test Cases", h1_style))
    story.append(Paragraph(
        "The application has been verified using the following testing protocols:",
        body_style
    ))

    test_data = [
        [
            Paragraph("Test Scenario", table_hdr_style), 
            Paragraph("Expected Result", table_hdr_style),
            Paragraph("Verification Status", table_hdr_style)
        ],
        [
            Paragraph("Upload PNG in Visual Sandbox (ECB)", table_cell_style),
            Paragraph("Scrambled output displays outlines of original features (ECB leakage).", table_cell_style),
            Paragraph("<b>PASSED</b>", table_cell_style)
        ],
        [
            Paragraph("Upload PNG in Visual Sandbox (GCM)", table_cell_style),
            Paragraph("Scrambled output is complete white noise. No details visible.", table_cell_style),
            Paragraph("<b>PASSED</b>", table_cell_style)
        ],
        [
            Paragraph("Decrypt Visual Hex payload", table_cell_style),
            Paragraph("Scrambled pixels restored exactly to original PNG. Lossless.", table_cell_style),
            Paragraph("<b>PASSED</b>", table_cell_style)
        ],
        [
            Paragraph("Encrypt arbitrary PDF in Lockbox", table_cell_style),
            Paragraph("Downloads secure <code>.enc</code> file. Unreadable as standard PDF.", table_cell_style),
            Paragraph("<b>PASSED</b>", table_cell_style)
        ],
        [
            Paragraph("Decrypt <code>.enc</code> file in Lockbox", table_cell_style),
            Paragraph("Restores the original PDF file perfectly. SHA256 matches.", table_cell_style),
            Paragraph("<b>PASSED</b>", table_cell_style)
        ]
    ]

    test_table = Table(test_data, colWidths=[150, 240, 114])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, c_light]),
    ]))
    story.append(test_table)
    
    story.append(Spacer(1, 15))
    story.append(Paragraph("10. Conclusion", h1_style))
    story.append(Paragraph(
        "Symmetric encryption via AES is a foundational pillar of modern cybersecurity. "
        "As demonstrated by this project, encrypting raw files securely shields information from prying eyes, "
        "while visual scramblers serve as a powerful pedagogical tool. The project successful shows "
        "the danger of ECB mode and the robust security of block chaining and authentication. "
        "This project is ready for deploy and presentation.",
        body_style
    ))

    # Build PDF using our custom NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)


if __name__ == "__main__":
    build_pdf()
    print("PDF successfully generated.")
