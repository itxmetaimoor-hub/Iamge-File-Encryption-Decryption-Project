import os
import base64
import subprocess
import mimetypes
from flask import Flask, request, jsonify, render_template, send_file
import io

import encryptor

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB upload limit

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/encrypt-file', methods=['POST'])
def api_encrypt_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['file']
        password = request.form.get('password', '')
        mode = request.form.get('mode', 'GCM')
        key_size_bits = int(request.form.get('keySize', 256))
        
        if not password:
            return jsonify({"error": "Password is required"}), 400
            
        key_size = key_size_bits // 8  # convert bits to bytes
        file_bytes = file.read()
        
        orig_filename = file.filename or "file.bin"
        base, ext = os.path.splitext(orig_filename)
        
        encrypted_bytes = encryptor.encrypt_file(file_bytes, password, mode, key_size, file_ext=ext)
        
        enc_filename = f"{base}_{mode.lower()}.enc"
        
        response = send_file(
            io.BytesIO(encrypted_bytes),
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=enc_filename
        )
        response.headers["Access-Control-Expose-Headers"] = "Content-Disposition"
        return response
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/decrypt-file', methods=['POST'])
def api_decrypt_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
            
        file = request.files['file']
        password = request.form.get('password', '')
        
        if not password:
            return jsonify({"error": "Password is required"}), 400
            
        encrypted_bytes = file.read()
        decrypted_bytes, file_ext = encryptor.decrypt_file(encrypted_bytes, password)
        
        # Determine restoration filename
        orig_filename = file.filename or "file.enc"
        base, _ = os.path.splitext(orig_filename)
        if base.endswith("_ecb") or base.endswith("_cbc") or base.endswith("_ctr") or base.endswith("_gcm"):
            base = base[:-4]
            
        # Use stored file extension if found, otherwise default to .png
        ext = file_ext if file_ext else ".png"
        dec_filename = f"{base}_decrypted{ext}"
        
        mime_type, _ = mimetypes.guess_type(dec_filename)
        if not mime_type:
            mime_type = "application/octet-stream"
            
        response = send_file(
            io.BytesIO(decrypted_bytes),
            mimetype=mime_type,
            as_attachment=True,
            download_name=dec_filename
        )
        response.headers["Access-Control-Expose-Headers"] = "Content-Disposition"
        return response
    except Exception as e:
        return jsonify({"error": f"Decryption failed. Ensure the correct key and file format. Details: {str(e)}"}), 400

@app.route('/api/encrypt-visual', methods=['POST'])
def api_encrypt_visual():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
            
        file = request.files['file']
        password = request.form.get('password', '')
        mode = request.form.get('mode', 'GCM')
        key_size_bits = int(request.form.get('keySize', 256))
        
        if not password:
            return jsonify({"error": "Password is required"}), 400
            
        key_size = key_size_bits // 8
        image_bytes = file.read()
        
        scrambled_png_bytes, raw_ciphertext, original_mode, width, height = encryptor.encrypt_pixels(
            image_bytes, password, mode, key_size
        )
        
        scrambled_b64 = base64.b64encode(scrambled_png_bytes).decode('utf-8')
        ciphertext_hex = raw_ciphertext.hex()
        
        return jsonify({
            "scrambled_image": f"data:image/png;base64,{scrambled_b64}",
            "ciphertext_hex": ciphertext_hex,
            "original_mode": original_mode,
            "width": width,
            "height": height,
            "ciphertext_len_bytes": len(raw_ciphertext)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/decrypt-visual', methods=['POST'])
def api_decrypt_visual():
    try:
        data = request.json or {}
        ciphertext_hex = data.get('ciphertext_hex', '')
        password = data.get('password', '')
        original_mode = data.get('original_mode', 'RGB')
        width = data.get('width', 0)
        height = data.get('height', 0)
        
        if not ciphertext_hex or not password or not width or not height:
            return jsonify({"error": "Missing parameters"}), 400
            
        raw_ciphertext = bytes.fromhex(ciphertext_hex)
        decrypted_png_bytes = encryptor.decrypt_pixels(
            raw_ciphertext, password, original_mode, width, height
        )
        
        decrypted_b64 = base64.b64encode(decrypted_png_bytes).decode('utf-8')
        
        return jsonify({
            "decrypted_image": f"data:image/png;base64,{decrypted_b64}"
        })
    except Exception as e:
        return jsonify({"error": f"Decryption failed: {str(e)}"}), 400

@app.route('/api/generate-report', methods=['GET'])
def api_generate_report():
    try:
        # Run the generate_pdf.py script to compile the PDF report
        pdf_path = os.path.join(os.path.dirname(__file__), "AES_Image_Encryption_Project.pdf")
        
        # Run generate_pdf.py script
        subprocess.run(["python", "generate_pdf.py"], check=True)
        
        if os.path.exists(pdf_path):
            return send_file(
                pdf_path,
                mimetype="application/pdf",
                as_attachment=True,
                download_name="AES_Image_Encryption_Project.pdf"
            )
        else:
            return jsonify({"error": "PDF file was not created by the generator script."}), 500
    except Exception as e:
        return jsonify({"error": f"Failed to generate PDF report: {str(e)}"}), 500

if __name__ == '__main__':
    # Run locally on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
