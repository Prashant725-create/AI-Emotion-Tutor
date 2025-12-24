// offscreen.js - DEBUG MODE
import { FilesetResolver, FaceLandmarker } from "./vision_bundle.js";

let faceLandmarker;
let lastVideoTime = -1;
let video;

async function setupAI() {
    console.log("🚀 Starting AI Setup...");
    try {
        const vision = await FilesetResolver.forVisionTasks(".");
        faceLandmarker = await FaceLandmarker.createFromOptions(vision, {
            baseOptions: {
                modelAssetPath: "face_landmarker.task",
                delegate: "GPU"
            },
            outputFaceBlendshapes: true,
            runningMode: "VIDEO",
            numFaces: 1
        });
        console.log("✅ AI Model Loaded!");
        startCamera();
    } catch (error) {
        console.error("❌ AI Crash:", error);
    }
}

async function startCamera() {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true });
    video = document.createElement('video');
    video.srcObject = stream;
    video.autoplay = true;
    document.body.append(video);
    video.addEventListener("loadeddata", predictWebcam);
}

async function predictWebcam() {
    if (video.currentTime !== lastVideoTime) {
        lastVideoTime = video.currentTime;
        const startTimeMs = performance.now();
        
        if (faceLandmarker) {
            const result = faceLandmarker.detectForVideo(video, startTimeMs);
            
            // Debug: Check if face is found
            if (result.faceBlendshapes && result.faceBlendshapes.length > 0) {
                analyzeEmotion(result.faceBlendshapes[0].categories);
            } 
        }
    }
    requestAnimationFrame(predictWebcam);
}

let sadFrameCount = 0;

function analyzeEmotion(blendshapes) {
    const getScore = (name) => {
        const shape = blendshapes.find(s => s.categoryName === name);
        return shape ? shape.score : 0;
    };

    // Calculate Sadness Score
    const frown = getScore('mouthFrownLeft') + getScore('mouthFrownRight');
    const brow = getScore('browInnerUp');
    const score = frown + brow;

    // --- DEBUGGING: PRINT SCORE TO CONSOLE ---
    // This will spam your console with numbers so you can see if it reacts
    console.log("Sad Score:", score.toFixed(2)); 
    // -----------------------------------------

    // LOWER THRESHOLD: Changed from 0.4 to 0.15 for testing
    if (score > 0.15) { 
        sadFrameCount++;
    } else {
        sadFrameCount = 0;
    }

    // Faster Trigger: Changed from 30 frames to 10 frames (approx 0.3 seconds)
    if (sadFrameCount > 10) {
        console.log("🚨 TRIGGER: Sending Alert!");
        chrome.runtime.sendMessage({ type: "emotion_alert", emotion: "sad" });
        sadFrameCount = 0; 
    }

    // --- KEEP ALIVE HEARTBEAT ---
// Send a "ping" every 20 seconds to stop the background script from sleeping
setInterval(() => {
    chrome.runtime.sendMessage({ type: "keep_alive" });
}, 20000);
}

setupAI();