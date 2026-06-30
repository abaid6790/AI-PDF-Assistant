const chatBox = document.getElementById("chat-box");
const input = document.getElementById("question");
const sendBtn = document.getElementById("send-btn");
const uploadBtn = document.querySelector(".upload-btn");
const pdfInput = document.getElementById("pdf-input");
const newChatBtn = document.querySelector(".new-chat-btn");
const themeBtn = document.getElementById("themeBtn");
const historyList = document.querySelector(".history-list");
const pdfName = document.getElementById("pdf-name");
const documentType =document.getElementById("document-type");
let currentPDF = null;
// Theme
let currentTheme = localStorage.getItem("theme") || "dark";
document.addEventListener("DOMContentLoaded", () => {
    applyTheme(currentTheme);
    loadWelcomeMessage();
    autoResize();
});
// Theme Function
function applyTheme(theme) {
    document.body.classList.remove("dark", "light");
    document.body.classList.add(theme);
    currentTheme = theme;
    localStorage.setItem("theme", theme);
    themeBtn.textContent = theme === "dark" ? "☀️" : "🌙";
}
themeBtn.onclick = () => {
    applyTheme(currentTheme === "dark" ? "light" : "dark");
};
// Welcome
function loadWelcomeMessage() {
    if (chatBox.children.length > 0) return;
    appendMessage(
        "assistant",
        "👋 Welcome! Upload a PDF to begin chatting."
    );
}
// Auto Resize
function autoResize() {
    input.addEventListener("input", () => {
        input.style.height = "auto";
        input.style.height = input.scrollHeight + "px";
    });
}
function appendMessage(type, text) {
    const message = document.createElement("div");
    message.className = `message ${type}`;
    message.innerHTML = `
        <div class="message-content">
            ${text}
        </div>
    `;
    chatBox.appendChild(message);
    scrollBottom();
}
// Scroll
function scrollBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}
// Send Message
sendBtn.onclick = async () => {
    if (!currentPDF) {
        appendMessage(
            "assistant",
            "⚠️ Please upload a PDF first."
        );
        return;
    }
    const text = input.value.trim();
    if (!text) return;
    appendMessage("user", text);
    input.value = "";
    input.style.height = "auto";
    try {
        const apiResponse = await fetch("/search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                pdf: currentPDF,
                question: text
            })
        });
        const data = await apiResponse.json();
        if (!data.success) {
            appendMessage("assistant", data.message);
            return;
        }
        let html = "";
        if (data.pdf_answer) {
            html += `
            <div class="answer-card pdf-answer">
                <h3>📄 According to PDF</h3>
                <p>${data.pdf_answer}</p>
            </div>
            `;
        }
        if (data.ai_answer) {
            html += `
            <div class="answer-card ai-answer">
                <h3>🤖 AI Explanation</h3>
                <p>${data.ai_answer}</p>
            </div>
            `;
        }
        appendMessage("assistant", html);
    }
    catch (error) {
        console.error(error);
        appendMessage(
            "assistant",
            "❌ Search failed."
        );
    }
};
// Enter to Send
input.addEventListener("keydown", function(e){
    if(e.key==="Enter" && !e.shiftKey){
        e.preventDefault();
        sendBtn.click();
    }
});
// New Chat
newChatBtn.onclick = async () => {
    await fetch("/new_chat", {
        method: "POST"
    });
    chatBox.innerHTML = "";
    currentPDF = null;
    pdfName.textContent = "No PDF Selected";
    input.value = "";
    loadWelcomeMessage();
};
// PDF Upload
// Open File Picker
uploadBtn.onclick = () => {pdfInput.click();};
// File Selected
pdfInput.addEventListener("change", uploadPDF);
// Upload Function
async function uploadPDF() {
    const file = pdfInput.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append(
        "document_type",
        documentType.value
    );
    formData.append("pdf", file);
    uploadBtn.disabled = true;
    uploadBtn.textContent = "Uploading...";
    appendMessage("assistant", "📄 Uploading PDF...");
    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        if (!data.success) {
            appendMessage(
                "assistant",
                "❌ " + data.message
            );
        } else {
            currentPDF = data.filename;
            pdfName.textContent = currentPDF;
            appendMessage(
                "assistant",
            `✅ PDF Ready
            📄 File: ${data.filename}
            📑 Pages: ${data.pages}
            💾 Size: ${data.size} MB
            📝 Characters: ${data.characters}
            📦 Chunks: ${data.chunks}
            🧠 Embeddings: ${data.embeddings}
            💾 Vector Store: ${data.vector_store ? "Created" : "Failed"}
            Ready for AI processing.`
            );
        }
    }
    catch(error){
        appendMessage(
            "assistant",
            "Server Error."
        );
        console.error(error);
    }
    finally{
        uploadBtn.disabled=false;
        uploadBtn.textContent="Upload PDF";
        pdfInput.value="";
    }
}
// Demo Chat History
const demoChats=[
    "Machine Learning",
    "Python",
    "Deep Learning"
];
demoChats.forEach(chat=>{
    const div=document.createElement("div");
    div.className="history-item";
    div.textContent=chat;
    historyList.appendChild(div);
});
console.log("Phase 2 Part 2 Loaded");