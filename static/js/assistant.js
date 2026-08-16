document.addEventListener("DOMContentLoaded", function () {

    const messageInput = document.getElementById("messageInput");
    const sendButton = document.getElementById("sendButton");
    const chatBox = document.getElementById("chatBox");
    const clearButton = document.getElementById("clearChat");
    const voiceButton = document.getElementById("voiceButton");

    console.log("Aegis Assistant loaded");


    /* ==============================
       ADD MESSAGE
    ============================== */

    function addMessage(text, sender, typing = false) {

        const wrapper = document.createElement("div");

        wrapper.className =
            sender === "user"
                ? "message user-message"
                : "message ai-message";


        const avatar = document.createElement("div");

        avatar.className = "message-avatar";

        avatar.innerHTML =
            sender === "user"
                ? '<i class="bi bi-person-fill"></i>'
                : '<i class="bi bi-stars"></i>';


        const content = document.createElement("div");

        content.className = "message-content";


        const name = document.createElement("small");

        name.className = "message-name";

        name.textContent =
            sender === "user"
                ? "You"
                : "Aegis";


        const bubble = document.createElement("div");

        bubble.className = "message-bubble";


        if (typing) {

            bubble.innerHTML =
                '<span class="typing-dot"></span>' +
                '<span class="typing-dot"></span>' +
                '<span class="typing-dot"></span>';

        } else {

            bubble.textContent = text;

        }


        content.appendChild(name);
        content.appendChild(bubble);

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        chatBox.appendChild(wrapper);

        chatBox.scrollTop = chatBox.scrollHeight;

        return wrapper;
    }


    /* ==============================
       TEXT TO SPEECH
    ============================== */

    function speakText(text) {

        if (!window.speechSynthesis) {
            console.log("Speech synthesis not supported");
            return;
        }

        if (!text) {
            return;
        }

        window.speechSynthesis.cancel();

        const speech =
            new SpeechSynthesisUtterance(text);

        speech.lang = "en-IN";
        speech.rate = 0.95;
        speech.pitch = 1;
        speech.volume = 1;

        speech.onstart = function () {
            console.log("Aegis voice started");
        };

        speech.onend = function () {
            console.log("Aegis voice finished");
        };

        speech.onerror = function (event) {
            console.error("Speech error:", event.error);
        };

        window.speechSynthesis.speak(speech);
    }


    /* ==============================
       SEND MESSAGE
    ============================== */

    async function sendMessage() {

        const message =
            messageInput.value.trim();

        if (!message) {
            return;
        }


        addMessage(message, "user");

        messageInput.value = "";

        sendButton.disabled = true;


        const typing =
            addMessage(
                "Aegis is thinking...",
                "ai",
                true
            );


        try {

            console.log(
                "Sending:",
                message
            );


            const response =
                await fetch(
                    "/api/assistant",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json",

                            "Accept":
                                "application/json"
                        },

                        body:
                            JSON.stringify({
                                message: message
                            })
                    }
                );


            console.log(
                "API status:",
                response.status
            );


            if (typing) {
                typing.remove();
            }


            const data =
                await response.json();


            console.log(
                "API response:",
                data
            );


            if (data.success) {

                addMessage(
                    data.response,
                    "ai"
                );

                speakText(
                    data.response
                );

            } else {

                addMessage(
                    data.message ||
                    "Aegis could not process your request.",
                    "ai"
                );

            }


        } catch (error) {

            console.error(
                "Aegis error:",
                error
            );


            if (typing) {
                typing.remove();
            }


            addMessage(
                "I cannot connect to the Aegis AI service. Please check that Flask is running.",
                "ai"
            );

        }


        sendButton.disabled = false;

        messageInput.focus();
    }


    /* ==============================
       SEND BUTTON
    ============================== */

    sendButton.addEventListener(
        "click",
        sendMessage
    );


    /* ==============================
       ENTER KEY
    ============================== */

    messageInput.addEventListener(
        "keydown",
        function (event) {

            if (
                event.key === "Enter" &&
                !event.shiftKey
            ) {

                event.preventDefault();

                sendMessage();
            }
        }
    );


    /* ==============================
       QUICK QUESTIONS
    ============================== */

    document
        .querySelectorAll(".quick-question")
        .forEach(function (button) {

            button.addEventListener(
                "click",
                function () {

                    const question =
                        button.dataset.question;

                    messageInput.value =
                        question;

                    sendMessage();
                }
            );

        });


    /* ==============================
       CLEAR CHAT
    ============================== */

    clearButton.addEventListener(
        "click",
        function () {

            window.speechSynthesis.cancel();

            chatBox.innerHTML = "";

            addMessage(
                "Hello! I'm Aegis, your FraudShield AI security assistant. Ask me about fraud, risk, transactions, alerts, or your security summary.",
                "ai"
            );

        }
    );


    /* ==============================
       VOICE INPUT
    ============================== */

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;


    if (
        SpeechRecognition &&
        voiceButton
    ) {

        const recognition =
            new SpeechRecognition();


        recognition.lang = "en-IN";

        recognition.continuous = false;

        recognition.interimResults = false;


        voiceButton.addEventListener(
            "click",
            function () {

                try {

                    recognition.start();

                    voiceButton.classList.add(
                        "listening"
                    );

                } catch (error) {

                    console.log(
                        "Recognition already running"
                    );

                }

            }
        );


        recognition.onresult =
            function (event) {

                const text =
                    event.results[0][0].transcript;

                console.log(
                    "Voice input:",
                    text
                );

                messageInput.value = text;

                sendMessage();

            };


        recognition.onend =
            function () {

                voiceButton.classList.remove(
                    "listening"
                );

            };


        recognition.onerror =
            function (event) {

                console.error(
                    "Voice recognition:",
                    event.error
                );

                voiceButton.classList.remove(
                    "listening"
                );

            };

    } else {

        console.log(
            "Speech recognition not supported"
        );

    }


    /* ==============================
       INITIAL MESSAGE
    ============================== */

    if (chatBox.children.length === 0) {

        addMessage(
            "Hello! I'm Aegis, your FraudShield AI security assistant. Ask me about fraud, risk, transactions, alerts, or your security summary.",
            "ai"
        );

    }

});