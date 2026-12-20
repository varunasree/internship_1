
from gemini_service import create_chat_session, get_gemini_response

print("Starting Movie Buddy Gemini Test...\n")

try:
    chat = create_chat_session()

    print("Movie Buddy: Hey! I'm ready to talk movies and TV shows!")
    print("Type 'exit' to stop.\n")

    while True:
        message = input("You: ")

        if message.lower().strip() == "exit":
            print("\nMovie Buddy: See you next time! 🍿")
            break

        reply = get_gemini_response(chat, message)

        print("\nMovie Buddy:", reply, "\n")

except Exception as e:
    print("Gemini Error:", str(e))
