

# import openai
# from openai import OpenAI
# import os

import os
from openai_service import OpenAIService
from context_manager import ContextManager
from command_handler import CommandHandler

# client = OpenAI() 

def main():

    print("Initializing WeiBook Chatbot...")
    
    api_key = os.getenv("OPENAI_API_KEY")
    
    # Initialize services
    openai_service = OpenAIService(api_key)
    context_manager = ContextManager()
    command_handler = CommandHandler()
    
    print("Chatbot ready! Type /help for commands, or just start chatting.\n")

    running = True
    while running:
        try:
            # Get user input
            user_input = input("> Usuario: ").strip()
            
            if not user_input:
                continue
            
            # Check if it's a command
            is_command, cmd, arg = command_handler.parse_command(user_input)
            
            if is_command:
                should_continue, response = command_handler.execute_command(
                    cmd, arg, context_manager, openai_service
                )
                
                print(f"< Bot: {response}")
                
                if not should_continue:
                    running = False
                
            else:
                # Regular chat message
                # Add user message to context
                context_manager.add_message("user", user_input)
                
                # Get response from OpenAI
                messages = context_manager.get_context()
                response = openai_service.chat_completion(messages)
                
                # Add assistant response to context
                context_manager.add_message("assistant", response)
                
                # Print response
                print(f"< Bot: {response}")
                
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
            running = False
        except Exception as e:
            print(f"< Bot: Error: {str(e)}")
            # Optional: Log the error for debugging
            # continue running despite errors

if __name__ == "__main__":
    main()


# START OF FILE

# def get_chat_completion(prompt, model="gpt-4o-mini"):
  
#    messages = [
#       {"role": "user", "content": prompt}
#     ]

#     # Making the API call
#    response =client.chat.completions.create(
#         model=model,
#         messages=messages,
#         temperature=0,
#     )

#    return response.choices[0].message.content

# response = get_chat_completion("Translate into Spanish: A professional NBA player broke a record last night, I'm excited to see him next season!")
# print(response)

# END OF FILE
