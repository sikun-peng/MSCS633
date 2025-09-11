from chatterbot import ChatBot
from chatterbot.trainers import ChatterBotCorpusTrainer

def main():
    # Create chatbot instance
    chatbot = ChatBot("TerminalBot")
    
    # Train with English corpus
    trainer = ChatterBotCorpusTrainer(chatbot)
    trainer.train("chatterbot.corpus.english")
    
    print("ChatBot ready! Type 'quit' to exit.\n")
    
    while True:
        try:
            user_input = input("user: ")
            if user_input.lower() == "quit":
                print("bot: Goodbye!")
                break
            
            bot_response = chatbot.get_response(user_input)
            print(f"bot: {bot_response}")
        
        except (KeyboardInterrupt, EOFError):
            print("\nbot: Goodbye!")
            break

if __name__ == "__main__":
    main()