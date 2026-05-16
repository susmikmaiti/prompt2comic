// -------------------------------------------------
// BASIC ELEMENTS
// -------------------------------------------------
const chatBox = document.getElementById("chat-box");
const sendBtn = document.getElementById("send-btn");
const userInput = document.getElementById("user-input");

// Trigger send on click
sendBtn.addEventListener("click", sendMessage);

// Trigger send on Enter
userInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendMessage();
});

// -------------------------------------------------
// MAIN SEND FUNCTION
// -------------------------------------------------
function sendMessage() {
    const text = userInput.value.trim();
    if (text === "") return;

    addMessage(text, "user");
    userInput.value = "";

    showTyping();
    botReply(text);
}

// -------------------------------------------------
// ADD MESSAGE TO CHATBOX
// -------------------------------------------------
// function addMessage(text, type) {
//     const msg = document.createElement("div");
//     msg.classList.add("message", type);
//     msg.innerText = text;
//     chatBox.appendChild(msg);
//     chatBox.scrollTop = chatBox.scrollHeight;
// }

function addMessage(text, type) {
    const msg = document.createElement("div");
    msg.classList.add("message", type);
    msg.innerHTML = text;   // ✅ Now HTML tags get rendered
    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
}


// -------------------------------------------------
// SHOW TYPING INDICATOR
// -------------------------------------------------
function showTyping() {
    const typingDiv = document.createElement("div");
    typingDiv.classList.add("message", "bot");
    typingDiv.id = "typing-indicator";
    typingDiv.innerHTML = `
        <div class="typing">
            <span>.</span><span>.</span><span>.</span>
        </div>
    `;
    chatBox.appendChild(typingDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// -------------------------------------------------
// AI REPLY (CALLS BACKEND)
// -------------------------------------------------


async function botReply(text) {
    try {
        const response = await fetch("http://127.0.0.1:8000/generate", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ prompt: text })
        });

        const data = await response.json();

        // document.getElementById("typing-indicator").remove();

        // // ---  TEST RESPONSE  (No backend required) ---
        // const data = {
        //     story: { "Panel1": {"Learner":"Test","Teacher":"Test"}, "Panel2":{}, "Panel3":{}, "Panel4":{}, "Panel5":{}, "Panel6":{} },
        //     prompts: { "Prompt1": "test prompt", "Prompt2":"", "Prompt3":"", "Prompt4":"", "Prompt5":"", "Prompt6":"" },
        //     comic_url: "/generated/comic_page.png"
        // };

        // Remove typing indicator
        const typing = document.getElementById("typing-indicator");
        if (typing) typing.remove();

        const storyFormatted = JSON.stringify(data.story, null, 2);
        const promptsFormatted = JSON.stringify(data.prompts, null, 2);

        const reply = `
📘 *Story Generated*  
\`\`\`json
${storyFormatted}
\`\`\`

🎨 *Image Prompts*  
\`\`\`json
${promptsFormatted}
\`\`\`

📥 *Final Comic Output:*  
<img src="http://127.0.0.1:8000${data.comic_url}"
     style="max-width:100%; margin-top:10px; border-radius:8px;" />

<br><br>

<a href="http://127.0.0.1:8000${data.comic_url}"
   download="comic_page.png"
   style="color:#00a67e; font-weight:bold;">
   ⬇️ Download Comic Image
</a>
        `;

        addMessage(reply, "bot");

    } catch (err) {
        console.error(err);

        const typing = document.getElementById("typing-indicator");
        if (typing) typing.remove();

        addMessage("❌ ERROR: Could not reach backend. Check console.", "bot");
    }
}

