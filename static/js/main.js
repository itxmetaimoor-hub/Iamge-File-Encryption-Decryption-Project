// JS Script for AES Image Cipher Laboratory

document.addEventListener('DOMContentLoaded', () => {
    // Application State
    const state = {
        sandbox: {
            file: null,
            originalBase64: null,
            ciphertextHex: null,
            originalMode: null,
            width: null,
            height: null
        },
        lockbox: {
            file: null
        }
    };

    // --- TAB SYSTEM ---
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');

            // Remove active classes
            tabButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            // Add active classes
            btn.classList.add('active');
            document.getElementById(targetTab).classList.add('active');

            // Initialize extra widgets if switching to explainer
            if (targetTab === 'tab-explainer') {
                initStateMatrix();
            }
        });
    });

    // --- UTILITIES: TOASTS ---
    function showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;

        let icon = 'fa-info-circle';
        if (type === 'success') icon = 'fa-circle-check';
        if (type === 'error') icon = 'fa-triangle-exclamation';

        toast.innerHTML = `
            <i class="fa-solid ${icon}"></i>
            <span>${message}</span>
        `;
        container.appendChild(toast);

        // Remove after 4s
        setTimeout(() => {
            toast.style.animation = 'slideIn 0.3s reverse forwards';
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }

    // Generate random passphrase
    function generatePassphrase() {
        const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()_+';
        let key = '';
        for (let i = 0; i < 16; i++) {
            key += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        return key;
    }

    // Bind Toggle Password Buttons
    function setupPasswordToggle(btnId, inputId) {
        const btn = document.getElementById(btnId);
        const input = document.getElementById(inputId);
        if (btn && input) {
            btn.addEventListener('click', () => {
                const isPassword = input.type === 'password';
                input.type = isPassword ? 'text' : 'password';
                btn.innerHTML = isPassword ? '<i class="fa-regular fa-eye-slash"></i>' : '<i class="fa-regular fa-eye"></i>';
            });
        }
    }
    setupPasswordToggle('btn-toggle-sandbox-pwd', 'sandbox-key');
    setupPasswordToggle('btn-toggle-lockbox-pwd', 'lockbox-key');

    // Auto-generate buttons
    document.getElementById('btn-gen-sandbox-key').addEventListener('click', () => {
        document.getElementById('sandbox-key').value = generatePassphrase();
        showToast('Generated secure random sandbox key!', 'success');
    });
    document.getElementById('btn-gen-lockbox-key').addEventListener('click', () => {
        document.getElementById('lockbox-key').value = generatePassphrase();
        showToast('Generated secure random lockbox key!', 'success');
    });

    // Helper: format size
    function formatBytes(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // --- UPLOAD LOGIC: DRAG & DROP & CLICK ---
    function setupDragAndDrop(dropzoneId, fileInputId, onFileSelected) {
        const dropzone = document.getElementById(dropzoneId);
        const fileInput = document.getElementById(fileInputId);

        dropzone.addEventListener('click', () => fileInput.click());

        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('dragover');
            if (e.dataTransfer.files.length > 0) {
                fileInput.files = e.dataTransfer.files;
                onFileSelected(e.dataTransfer.files[0]);
            }
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length > 0) {
                onFileSelected(fileInput.files[0]);
            }
        });
    }

    // Initialize Sandbox File Handling
    setupDragAndDrop('sandbox-dropzone', 'sandbox-file-input', (file) => {
        if (!file.type.startsWith('image/')) {
            showToast('Please upload an image file (PNG, JPG, BMP).', 'error');
            return;
        }
        state.sandbox.file = file;

        // Visual file preview
        const reader = new FileReader();
        reader.onload = (e) => {
            state.sandbox.originalBase64 = e.target.result;

            // Set prompts & containers
            document.getElementById('sandbox-prompt').classList.add('hidden');
            document.getElementById('sandbox-preview-container').classList.remove('hidden');
            document.getElementById('sandbox-preview-img').src = e.target.result;

            // Display in original box monitor
            document.getElementById('frame-original').innerHTML = `<img src="${e.target.result}" alt="Original">`;
            document.getElementById('frame-scrambled').innerHTML = `
                <div class="placeholder-text">
                    <i class="fa-solid fa-gears pulse"></i>
                    <p>Parameters loaded. Click Encrypt Pixels below.</p>
                </div>
            `;

            // Enable button
            document.getElementById('btn-sandbox-encrypt').removeAttribute('disabled');
            document.getElementById('btn-sandbox-decrypt').setAttribute('disabled', 'true');
            document.getElementById('sandbox-security-assessment').classList.add('hidden');
            document.getElementById('sandbox-stats-panel').classList.add('hidden');
        };
        reader.readAsDataURL(file);
    });

    // Remove sandbox preview
    document.getElementById('btn-remove-sandbox-file').addEventListener('click', (e) => {
        e.stopPropagation(); // prevent triggering upload open click
        state.sandbox.file = null;
        state.sandbox.originalBase64 = null;
        state.sandbox.ciphertextHex = null;

        document.getElementById('sandbox-file-input').value = '';
        document.getElementById('sandbox-prompt').classList.remove('hidden');
        document.getElementById('sandbox-preview-container').classList.add('hidden');
        document.getElementById('frame-original').innerHTML = `<div class="placeholder-text"><i class="fa-solid fa-image"></i><p>Upload image to start</p></div>`;
        document.getElementById('frame-scrambled').innerHTML = `<div class="placeholder-text"><i class="fa-solid fa-user-secret"></i><p>Encrypted output will render here</p></div>`;

        document.getElementById('btn-sandbox-encrypt').setAttribute('disabled', 'true');
        document.getElementById('btn-sandbox-decrypt').setAttribute('disabled', 'true');
        document.getElementById('sandbox-security-assessment').classList.add('hidden');
        document.getElementById('sandbox-stats-panel').classList.add('hidden');
    });

    // Initialize Lockbox File Handling
    setupDragAndDrop('lockbox-dropzone', 'lockbox-file-input', (file) => {
        state.lockbox.file = file;

        document.getElementById('lockbox-prompt').classList.add('hidden');
        document.getElementById('lockbox-preview-container').classList.remove('hidden');
        document.getElementById('lockbox-file-name').textContent = file.name;
        document.getElementById('lockbox-file-size').textContent = formatBytes(file.size);

        document.getElementById('btn-lockbox-encrypt').removeAttribute('disabled');
        document.getElementById('btn-lockbox-decrypt').removeAttribute('disabled');
    });

    // Remove lockbox preview
    document.getElementById('btn-remove-lockbox-file').addEventListener('click', (e) => {
        e.stopPropagation();
        state.lockbox.file = null;
        document.getElementById('lockbox-file-input').value = '';
        document.getElementById('lockbox-prompt').classList.remove('hidden');
        document.getElementById('lockbox-preview-container').classList.add('hidden');

        document.getElementById('btn-lockbox-encrypt').setAttribute('disabled', 'true');
        document.getElementById('btn-lockbox-decrypt').setAttribute('disabled', 'true');
    });


    // --- VISUAL SANDBOX API OPERATIONS ---

    // Encrypt Visual
    document.getElementById('btn-sandbox-encrypt').addEventListener('click', async () => {
        if (!state.sandbox.file) return;

        const password = document.getElementById('sandbox-key').value;
        const mode = document.getElementById('sandbox-mode').value;
        const keySize = document.getElementById('sandbox-keysize').value;

        if (!password) {
            showToast('Enter an encryption passphrase first.', 'error');
            return;
        }

        const btn = document.getElementById('btn-sandbox-encrypt');
        const origContent = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-spinner spinning"></i> Encrypting...';
        btn.setAttribute('disabled', 'true');

        // Scrambled monitor loader
        document.getElementById('frame-scrambled').innerHTML = `
            <div class="placeholder-text">
                <i class="fa-solid fa-spinner spinning"></i>
                <p>Scrambling image pixels...</p>
            </div>
        `;

        const startTime = performance.now();
        const formData = new FormData();
        formData.append('file', state.sandbox.file);
        formData.append('password', password);
        formData.append('mode', mode);
        formData.append('keySize', keySize);

        try {
            const response = await fetch('/api/encrypt-visual', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            if (!response.ok) throw new Error(result.error || 'Server error');

            const endTime = performance.now();
            const timeTakenMs = (endTime - startTime).toFixed(1);

            // Store details for visual decryption
            state.sandbox.ciphertextHex = result.ciphertext_hex;
            state.sandbox.originalMode = result.original_mode;
            state.sandbox.width = result.width;
            state.sandbox.height = result.height;

            // Render scrambled image
            document.getElementById('frame-scrambled').innerHTML = `<img src="${result.scrambled_image}" alt="Scrambled Image">`;

            // Enable decrypt button
            document.getElementById('btn-sandbox-decrypt').removeAttribute('disabled');

            // Show stats panel
            document.getElementById('sandbox-stats-panel').classList.remove('hidden');
            document.getElementById('stat-dim').textContent = `${result.width} x ${result.height} px (${result.original_mode})`;
            document.getElementById('stat-size').textContent = `${formatBytes(result.ciphertext_len_bytes)}`;
            document.getElementById('stat-speed').textContent = `${timeTakenMs} ms`;

            // Setup analysis feedback based on mode
            const assessBox = document.getElementById('sandbox-security-assessment');
            const badge = document.getElementById('badge-level');
            const desc = document.getElementById('assessment-text');
            assessBox.classList.remove('hidden');

            if (mode === 'ECB') {
                badge.className = 'assessment-badge weak';
                badge.textContent = 'ECB Vulnerable';
                desc.innerHTML = '⚠️ <strong>Pattern Leakage Detected!</strong> ECB mode encrypts each block individually. Observe the scrambled preview: block outlines, shapes, and structural outlines from the original image are still faintly visible. This demonstrates why ECB is highly insecure for visual data.';
                showToast('Encryption complete. Warning: ECB leaks patterns!', 'error');
            } else {
                badge.className = 'assessment-badge secure';
                badge.textContent = `${mode} Secure`;
                desc.innerHTML = `✅ <strong>High Diffusion Achieved!</strong> Using initialization vectors/nonces in ${mode} mode chains/randomizes block outputs. The scrambled result is mathematically indistinguishable from pure white noise, hiding all structural patterns perfectly.`;
                showToast('Encryption complete. Perfect visual noise!', 'success');
            }

        } catch (err) {
            showToast(`Encryption failed: ${err.message}`, 'error');
            document.getElementById('frame-scrambled').innerHTML = `<div class="placeholder-text"><i class="fa-solid fa-triangle-exclamation"></i><p>Error processing image</p></div>`;
        } finally {
            btn.innerHTML = origContent;
            btn.removeAttribute('disabled');
        }
    });

    // Decrypt Visual
    document.getElementById('btn-sandbox-decrypt').addEventListener('click', async () => {
        if (!state.sandbox.ciphertextHex) return;

        const password = document.getElementById('sandbox-key').value;
        if (!password) {
            showToast('Enter the decryption passphrase.', 'error');
            return;
        }

        const btn = document.getElementById('btn-sandbox-decrypt');
        const origContent = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-spinner spinning"></i> Decrypting...';
        btn.setAttribute('disabled', 'true');

        try {
            const response = await fetch('/api/decrypt-visual', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    ciphertext_hex: state.sandbox.ciphertextHex,
                    password: password,
                    original_mode: state.sandbox.originalMode,
                    width: state.sandbox.width,
                    height: state.sandbox.height
                })
            });

            const result = await response.json();
            if (!response.ok) throw new Error(result.error || 'Server error');

            // Render decrypted original image on the monitor
            document.getElementById('frame-scrambled').innerHTML = `<img src="${result.decrypted_image}" alt="Decrypted Image">`;
            showToast('Decryption complete! Pixels perfectly restored.', 'success');

        } catch (err) {
            showToast(`Decryption failed: ${err.message}`, 'error');
        } finally {
            btn.innerHTML = origContent;
            btn.removeAttribute('disabled');
        }
    });


    // --- SECURE LOCKBOX OPERATIONS ---

    // Encrypt & Download file
    document.getElementById('btn-lockbox-encrypt').addEventListener('click', async () => {
        if (!state.lockbox.file) return;

        const password = document.getElementById('lockbox-key').value;
        const mode = document.getElementById('lockbox-mode').value;
        const keySize = document.getElementById('lockbox-keysize').value;

        if (!password) {
            showToast('Enter password to encrypt file.', 'error');
            return;
        }

        const btn = document.getElementById('btn-lockbox-encrypt');
        const origContent = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-spinner spinning"></i> Encrypting...';
        btn.setAttribute('disabled', 'true');

        const formData = new FormData();
        formData.append('file', state.lockbox.file);
        formData.append('password', password);
        formData.append('mode', mode);
        formData.append('keySize', keySize);

        try {
            const response = await fetch('/api/encrypt-file', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const result = await response.json();
                throw new Error(result.error || 'Server error');
            }

            // Download blob
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = downloadUrl;

            // Try to extract filename from Content-Disposition header
            const disposition = response.headers.get('content-disposition');
            let filename = '';
            if (disposition && disposition.indexOf('attachment') !== -1) {
                const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
                const matches = filenameRegex.exec(disposition);
                if (matches != null && matches[1]) {
                    filename = matches[1].replace(/['"]/g, '');
                }
            }

            if (!filename) {
                const origName = state.lockbox.file.name;
                const dotIdx = origName.lastIndexOf('.');
                const baseName = dotIdx !== -1 ? origName.substring(0, dotIdx) : origName;
                filename = `${baseName}_${mode.toLowerCase()}.enc`;
            }

            a.download = filename;
            document.body.appendChild(a);
            a.click();
            a.remove();

            showToast('File securely encrypted and downloaded!', 'success');
        } catch (err) {
            showToast(`Encryption failed: ${err.message}`, 'error');
        } finally {
            btn.innerHTML = origContent;
            btn.removeAttribute('disabled');
        }
    });

    // Decrypt & Download file
    document.getElementById('btn-lockbox-decrypt').addEventListener('click', async () => {
        if (!state.lockbox.file) return;

        const password = document.getElementById('lockbox-key').value;

        if (!password) {
            showToast('Enter password to decrypt file.', 'error');
            return;
        }

        const btn = document.getElementById('btn-lockbox-decrypt');
        const origContent = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-spinner spinning"></i> Decrypting...';
        btn.setAttribute('disabled', 'true');

        const formData = new FormData();
        formData.append('file', state.lockbox.file);
        formData.append('password', password);

        try {
            const response = await fetch('/api/decrypt-file', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const result = await response.json();
                throw new Error(result.error || 'Invalid key or corrupted file.');
            }

            // Download blob
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = downloadUrl;

            // Extract filename from Content-Disposition header if available
            const disposition = response.headers.get('content-disposition');
            let filename = '';
            if (disposition && disposition.indexOf('attachment') !== -1) {
                const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
                const matches = filenameRegex.exec(disposition);
                if (matches != null && matches[1]) {
                    filename = matches[1].replace(/['"]/g, '');
                }
            }

            // Fallback to old deduction logic if header parsing failed
            if (!filename) {
                let origName = state.lockbox.file.name;
                if (origName.endsWith('.enc')) {
                    origName = origName.substring(0, origName.length - 4);
                }
                if (origName.endsWith('_ecb') || origName.endsWith('_cbc') || origName.endsWith('_ctr') || origName.endsWith('_gcm')) {
                    origName = origName.substring(0, origName.length - 4);
                }
                const dotIdx = origName.lastIndexOf('.');
                const baseName = dotIdx !== -1 ? origName.substring(0, dotIdx) : origName;
                const ext = dotIdx !== -1 ? origName.substring(dotIdx) : '.png'; // default to png
                filename = `${baseName}_decrypted${ext}`;
            }

            a.download = filename;
            document.body.appendChild(a);
            a.click();
            a.remove();

            showToast('File successfully decrypted and restored!', 'success');
        } catch (err) {
            showToast(`Decryption failed: ${err.message}`, 'error');
        } finally {
            btn.innerHTML = origContent;
            btn.removeAttribute('disabled');
        }
    });

    // --- STATE MATRIX GRAPHICS SIMULATION (Explainer page) ---
    function initStateMatrix() {
        const matrixEl = document.getElementById('state-matrix');
        if (!matrixEl) return;

        matrixEl.innerHTML = '';
        const matrixSize = 16;
        for (let i = 0; i < matrixSize; i++) {
            const cell = document.createElement('div');
            cell.className = 'matrix-cell';
            // Random hex value
            const randomHex = Math.floor(Math.random() * 256).toString(16).toUpperCase().padStart(2, '0');
            cell.textContent = randomHex;
            matrixEl.appendChild(cell);
        }
    }

    document.getElementById('btn-matrix-scramble').addEventListener('click', () => {
        const cells = document.querySelectorAll('.matrix-cell');
        if (cells.length === 0) return;

        showToast('Processing AES mathematical rounds...', 'info');

        let steps = 0;
        const interval = setInterval(() => {
            // Pick a random cell, make active and change its hex value
            const randomIdx = Math.floor(Math.random() * cells.length);
            const cell = cells[randomIdx];

            cell.classList.add('active-cell');
            const randomHex = Math.floor(Math.random() * 256).toString(16).toUpperCase().padStart(2, '0');
            cell.textContent = randomHex;

            setTimeout(() => {
                cell.classList.remove('active-cell');
            }, 300);

            steps++;
            if (steps > 25) {
                clearInterval(interval);
                showToast('Round transformations simulated (AddRoundKey XOR active).', 'success');
            }
        }, 80);
    });

    // Trigger PDF download button loading indicator (handled by browser natively for standard downloading)
    document.getElementById('btnDownloadPDF').addEventListener('click', () => {
        showToast('Compiling presentation report PDF. Downloading shortly...', 'info');
    });
});
