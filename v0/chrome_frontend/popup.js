document.addEventListener("DOMContentLoaded", () => {
  const promptInput = document.getElementById("promptInput");
  const sendBtn = document.getElementById("sendBtn");
  const status = document.getElementById("status");

  sendBtn.addEventListener("click", async () => {
    const text = promptInput.value.trim();
    if (!text) {
      status.textContent = "Please enter a prompt.";
      return;
    }

    status.textContent = "Sending prompt...";
    console.log("Sending to FastAPI:", text);

    try {
      const resp = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ prompt: text })
      });

      console.log("Response status:", resp.status);

      if (!resp.ok) {
        const errorText = await resp.text();
        console.error("Server error:", errorText);
        status.textContent = `Server error (${resp.status}): ${errorText}`;
        return;
      }

      const data = await resp.json();
      console.log("Response JSON:", data);

      status.textContent = "Response:\n" + (data.reply ?? "<no reply field>");
    } catch (err) {
      console.error("Fetch failed:", err);
      status.textContent = "Request failed: " + err.message;
    }
  });
});