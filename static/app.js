function handleKeyPress(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
}

// Simple delay helper
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

async function sendMessage() {
    const input = document.getElementById("question");
    const chat = document.getElementById("chat");

    const question = input.value.trim();
    if (!question) return;

    // Show user message at the bottom
    chat.innerHTML += `
        <div class="text-right">
            <div class="inline-block bg-blue-500 text-white p-2 rounded">
                ${question}
            </div>
        </div>
    `;

    input.value = "";
    input.disabled = true;

    const loadingId = "loading-" + Date.now();
    chat.innerHTML += `<div id="${loadingId}" class="inline-block bg-gray-300 p-2 rounded animate-pulse"></div>`;
    const loadingDiv = document.getElementById(loadingId);

    // Sequential status updates
    loadingDiv.innerText = "Thinking...";
    await sleep(2000);

    loadingDiv.innerText = "Retrieving context...";
    await sleep(5000);

    loadingDiv.innerText = "Generating answer...";
    await sleep(8000);

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question: question })
        });

        const data = await response.json();

        // Remove loading
        loadingDiv.remove();

        // Show answer
        chat.innerHTML += `
            <div class="text-left">
                <div class="inline-block bg-gray-200 p-2 rounded">
                    ${data.answer}
                </div>
            </div>
        `;

    } catch (error) {
        loadingDiv.remove();
        chat.innerHTML += `
            <div class="text-left">
                <div class="inline-block bg-red-300 p-2 rounded">
                    Error contacting server.
                </div>
            </div>
        `;
    }

    input.disabled = false;
    input.focus();
    // Scroll chat to bottom
    chat.scrollTop = chat.scrollHeight;
}