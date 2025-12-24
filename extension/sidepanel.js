// Elements
const chatContainer = document.getElementById('chat-container');
const cropContainer = document.getElementById('crop-container');
const cropImage = document.getElementById('crop-image');

const mainControls = document.getElementById('main-controls');
const cropControls = document.getElementById('crop-controls');

const btnCapture = document.getElementById('btn-capture');
const btnConfirm = document.getElementById('btn-confirm');
const btnCancel = document.getElementById('btn-cancel');

let cropper = null; // We will store the cropper tool here

// 1. Helper: Add Message
function addMessage(text, type) {
    const div = document.createElement('div');
    div.className = `message ${type}`;
    div.innerText = text;
    chatContainer.appendChild(div);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// 2. Helper: Blob Converter
function base64ToBlob(base64, mimeType) {
    const byteCharacters = atob(base64.split(',')[1]);
    const byteNumbers = new Array(byteCharacters.length);
    for (let i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i);
    }
    return new Blob([new Uint8Array(byteNumbers)], { type: mimeType });
}

// 3. CAPTURE CLICK
btnCapture.addEventListener('click', async () => {
    btnCapture.innerText = "Capturing...";
    
    try {
        // Ask background.js to take screenshot
        const response = await chrome.runtime.sendMessage({ action: "capture_screen" });
        if (response.error) throw new Error(response.error);

        // Switch UI to "Crop Mode"
        showCropMode(response.imageUri);
        
    } catch (error) {
        console.error(error);
        addMessage("Error: " + (error.message || "Check server connection"), "ai-msg");
    } finally {
        btnCapture.innerText = "📸 Capture & Crop";
    }
});

// 4. SHOW CROPPER
function showCropMode(imageUri) {
    // Hide Chat, Show Crop
    chatContainer.style.display = 'none';
    mainControls.style.display = 'none';
    
    cropContainer.style.display = 'block';
    cropControls.style.display = 'flex';

    // Set Image Source
    cropImage.src = imageUri;

    // Destroy old cropper if it exists (cleanup)
    if (cropper) {
        cropper.destroy();
    }

    // Initialize New Cropper
    cropper = new Cropper(cropImage, {
        viewMode: 1,      // Restrict crop box to image size
        autoCropArea: 0.8 // Start with 80% selection
    });
}

// 5. CONFIRM / SOLVE
btnConfirm.addEventListener('click', async () => {
    if (!cropper) return;

    btnConfirm.disabled = true;
    btnConfirm.innerText = "Processing...";

    // A. Get the cropped image data
    cropper.getCroppedCanvas().toBlob(async (blob) => {
        
        // B. Switch back to Chat UI
        resetUI();
        addMessage("Thinking...", "ai-msg");

        // C. Send to Server
        const formData = new FormData();
        formData.append("file", blob, "cropped_question.png");

        try {
            const response = await fetch("http://127.0.0.1:8000/solve-image", {
                method: "POST",
                body: formData
            });

            if (!response.ok) throw new Error("Server Error");

            const result = await response.json();
            
            if (result.success) {
                addMessage(`Detected: "${result.text_detected}"`, "user-msg");
                addMessage(result.solution, "ai-msg");
                
                
                chrome.runtime.sendMessage({ action: "resume_monitoring" });
                // ---------------------
                
            } else {
                addMessage(`Error: ${result.solution}`, "ai-msg");
            }

        } catch (error) {
            addMessage("Error connecting to AI Tutor backend.", "ai-msg");
        } finally {
            btnConfirm.disabled = false;
            btnConfirm.innerText = "✅ Solve";
        }
    });
});

// 6. CANCEL
btnCancel.addEventListener('click', resetUI);

function resetUI() {
    cropContainer.style.display = 'none';
    cropControls.style.display = 'none';
    
    chatContainer.style.display = 'flex';
    mainControls.style.display = 'flex';

    if (cropper) {
        cropper.destroy();
        cropper = null;
    }

    
    chrome.runtime.sendMessage({ action: "resume_monitoring" });
    // ---------------------
}