const input = document.getElementById("question");
const button = document.getElementById("send-btn");
const chatBox = document.getElementById("chat-box");

function scrollBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}

function createActions(messageDiv) {

    const actions = document.createElement("div");
    actions.className = "message-actions";

    actions.innerHTML = `
        <button class="copy-btn">📋 Copy</button>
        <button class="edit-btn">✏ Edit</button>
        <button class="delete-btn">🗑 Delete</button>
        <button class="regen-btn">🔄 Regenerate</button>
    `;

    messageDiv.appendChild(actions);

    //---------------------------------
    // Copy
    //---------------------------------

    actions.querySelector(".copy-btn")
        .onclick = () => {

            navigator.clipboard.writeText(
                messageDiv.innerText
            );

            alert("Copied!");

        };

    //---------------------------------
    // Delete
    //---------------------------------

    actions.querySelector(".delete-btn")
        .onclick = () => {

            if(confirm("Delete this message?")){

                messageDiv.remove();

            }

        };

    //---------------------------------
    // Edit
    //---------------------------------

    actions.querySelector(".edit-btn")
        .onclick = () => {

            input.value =
                messageDiv.innerText;

            input.focus();

        };

    //---------------------------------
    // Regenerate
    //---------------------------------

    actions.querySelector(".regen-btn")
        .onclick = () => {

            alert(
                "Regenerate will be added in Phase 3."
            );

        };

}

function addUserMessage(text){

    const div = document.createElement("div");

    div.className = "user-message";

    div.innerHTML = `

        <div class="message">

            ${text}

        </div>

    `;

    createActions(div);

    chatBox.appendChild(div);

    scrollBottom();

}

function formatResponse(text){

    if(!text) return "";

    return text

        .replace(/\n/g,"<br>")

        .replace(/\*\*(.*?)\*\*/g,"<strong>$1</strong>")

        .replace(/```([\s\S]*?)```/g,function(match,code){

            return `
                <pre class="code-block">
<code>${code}</code>
                </pre>
            `;

        });

}

function addBotMessage(data){

    const div = document.createElement("div");

    div.className = "bot-message";

    div.innerHTML = `

        <div class="pdf-card">

            <h3>📄 Answer from Uploaded PDF</h3>

            <div class="formatted-text">

                ${formatResponse(data.pdf_answer)}

            </div>

        </div>

        <div class="ai-card">

            <h3>🤖 AI Explanation</h3>

            <div class="formatted-text">

                ${formatResponse(data.ai_explanation)}

            </div>

        </div>

        <div class="source-card">

            <strong>📑 Source Pages:</strong>

            ${data.pages.join(", ")}

        </div>

    `;

    createActions(div);

    chatBox.appendChild(div);

    scrollBottom();

}

function loadingMessage(){

    const div = document.createElement("div");

    div.className = "bot-message";

    div.innerHTML = `

        <div class="loading">

            ⏳ Thinking...

        </div>

    `;

    chatBox.appendChild(div);

    scrollBottom();

    return div;

}

async function askAI(){

    const question = input.value.trim();

    if(question==="")
        return;

    addUserMessage(question);

    input.value="";

    const loading = loadingMessage();

    try{

        const response = await fetch(

            "/chat/ask",

            {

                method:"POST",

                headers:{

                    "Content-Type":"application/json"

                },

                body:JSON.stringify({

                    chat_id:CHAT_ID,

                    question:question

                })

            }

        );

        const data = await response.json();

        loading.remove();

        if(data.success){

            addBotMessage(data);

        }

        else{

            alert(data.message);

        }

    }

    catch(error){

        loading.remove();

        alert("Failed to contact AI.");

        console.error(error);

    }

}

button.addEventListener(

    "click",

    askAI

);

input.addEventListener(

    "keypress",

    function(e){

        if(e.key==="Enter"){

            askAI();

        }

    }

);

scrollBottom();