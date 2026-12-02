import gradio as gr
from groq import Groq
from google.colab import userdata

# 1. Groq API
client = Groq(api_key=os.environ("GROQ_API_KEY"))


# 2. Groq LLM
def ask_groq(question):

    if not question or not question.strip():
        return "Please try speaking again."

    if question.startswith("Error:"):
        return question

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": "Reply briefly in plain text suitable for speaking."
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Error: {str(e)}"


# 3. Speech-to-text
listen_js = """
() => new Promise((resolve) => {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        resolve("Error: Browser not supported.");
        return;
    }

    window.speechSynthesis.cancel();

    const recognition = new SpeechRecognition();

    recognition.lang = "en-US";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onresult = (event) => {
        resolve(event.results[0][0].transcript);
    };

    recognition.onerror = (event) => {
        resolve("Error: " + event.error);
    };

    recognition.onend = () => {
        resolve("Error: No speech detected.");
    };

    try {
        recognition.start();
    } catch (error) {
        resolve("Error: " + error.message);
    }
})
"""


# 4. Text-to-speech
speak_js = """
(text) => {

    if (!text || text.startsWith("Error:")) {
        return [];
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    speech.lang = "en-US";
    speech.rate = 1.0;

    window.speechSynthesis.speak(speech);

    return [];
}
"""


# 5. Close previous Gradio applications
gr.close_all()


# 6. Gradio Interface
with gr.Blocks() as demo:

    gr.Markdown("# AI Voice Assistant with Groq")

    question = gr.Textbox(
        label="Recognised Text",
        lines=3
    )

    answer = gr.Textbox(
        label="Groq AI Response",
        lines=5
    )

    speak = gr.Button(
        "🎤 Start Speaking",
        variant="primary"
    )

    submit = gr.Button("Send Text")

    replay = gr.Button("🔊 Replay Answer")

    clear = gr.Button("Clear Text")

    # Voice input
    speak.click(
        fn=None,
        outputs=question,
        js=listen_js
    ).then(
        fn=ask_groq,
        inputs=question,
        outputs=answer
    ).then(
        fn=None,
        inputs=answer,
        outputs=[],
        js=speak_js
    )

    # Manual text input
    submit.click(
        fn=ask_groq,
        inputs=question,
        outputs=answer
    ).then(
        fn=None,
        inputs=answer,
        outputs=[],
        js=speak_js
    )

    # Replay answer
    replay.click(
        fn=None,
        inputs=answer,
        outputs=[],
        js=speak_js
    )

    # Clear text
    clear.click(
        fn=lambda: ("", ""),
        outputs=[question, answer]
    )


if __name__ == '__main__':
  demo.launch(server_name='0.0.0.0', server_port=int(os.environ['PORT']) if 'PORT' in os.environ else None)
