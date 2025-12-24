// background.js

// Variable to track if we are currently helping the user
let isPaused = false; 

// 1. Open Side Panel when icon is clicked
chrome.sidePanel
  .setPanelBehavior({ openPanelOnActionClick: true })
  .catch((error) => console.error(error));

// 2. UNIFIED Message Listener
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {

  // --- CASE 0: Keep Alive Ping ---
  if (request.type === "keep_alive") {
    // Just return true to acknowledge and keep the connection alive
    return true; 
  }

  // ... (Rest of your existing code: capture_screen, emotion_alert, etc.) ...
  // --- CASE B: Screen Capture Request ---
  if (request.action === "capture_screen") {
    chrome.tabs.query({ active: true, lastFocusedWindow: true }, (tabs) => {
      if (tabs.length === 0) {
        sendResponse({ error: "No active tab found." });
        return;
      }
      chrome.tabs.captureVisibleTab(
        tabs[0].windowId,
        { format: "png" },
        (dataUrl) => {
          if (chrome.runtime.lastError) {
            sendResponse({ error: chrome.runtime.lastError.message });
          } else {
            sendResponse({ imageUri: dataUrl });
          }
        }
      );
    });
    return true; 
  }

  // --- CASE C: Emotion Alert (From Camera) ---
  if (request.type === "emotion_alert" && request.emotion === "sad") {
    
    // 🛑 THE FIX: If we are paused, IGNORE this alert.
    if (isPaused) {
        console.log("⚠️ Alert ignored (User is busy).");
        return; 
    }

    // Otherwise, show the notification
    chrome.notifications.create({
      type: 'basic',
      iconUrl: 'icon.png',
      title: 'AI Tutor',
      message: 'You seem confused. Click here for help!',
      priority: 2
    });
  }
});

// --- WECAM MANAGER ---
async function setupOffscreenDocument(path) {
  const existingContexts = await chrome.runtime.getContexts({
    contextTypes: ['OFFSCREEN_DOCUMENT']
  });
  if (existingContexts.length > 0) return;

  try {
    await chrome.offscreen.createDocument({
      url: path,
      reasons: ['USER_MEDIA'],
      justification: 'Monitoring user emotion for AI Tutor'
    });
  } catch (error) {
    if (!error.message.startsWith('Only a single offscreen')) {
      console.error(error);
    }
  }
}

setupOffscreenDocument('offscreen.html');

// 3. Open Side Panel when Notification is clicked
chrome.notifications.onClicked.addListener(() => {
  
  // 🛑 PAUSE MONITORING when user clicks the popup
  isPaused = true; 
  console.log("⏸️ Monitoring Paused (User clicked notification)");

  chrome.tabs.query({ active: true, lastFocusedWindow: true }, (tabs) => {
    if (tabs.length > 0) {
      chrome.sidePanel.open({ tabId: tabs[0].id });
    }
  });
});

