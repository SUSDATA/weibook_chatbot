class CommandHandler:
    """
    Parses and executes system commands for the chatbot.
    """
    
    @staticmethod
    def parse_command(user_input):
        """
        Parses user input to detect commands.
        Returns (is_command, command_name, argument)
        """
        if user_input.startswith('/'):
            parts = user_input.strip().split(maxsplit=1)
            command = parts[0][1:]  # Remove the leading '/'
            arg = parts[1] if len(parts) > 1 else None
            return True, command, arg
        return False, None, None
    
    @staticmethod
    def execute_command(command, arg, context_manager, openai_service):
        """
        Executes the given command with optional argument.
        Returns (should_continue, response_message)
        """
        if command == "help":
            help_text = """
Available Commands:
/help - Show this help message
/clear - Clear conversation context
/history - Show conversation info
/imagen <URL> - Analyze an image from URL
/exit - Exit the program
            """
            return True, help_text
        
        elif command == "clear":
            context_manager.clear_context()
            return True, "Conversation context cleared."
        
        elif command == "history":
            info = context_manager.get_history_info()
            response = f"Conversation History:\n"
            response += f"- Total messages: {info['total_messages']}\n"
            response += f"- User messages: {info['user_messages']}\n"
            response += f"- Assistant messages: {info['assistant_messages']}\n"
            response += f"- System prompt: {info['system_message']}"
            return True, response
        
        elif command == "imagen" or command == "image":
            if not arg:
                return True, "Error: Please provide an image URL. Usage: /imagen https://example.com/image.jpg"
            
            try:
                # Analyze the image
                analysis = openai_service.analyze_image(arg)
                # Add to context so we can ask follow-up questions
                context_manager.add_message("user", f"[Image analysis requested for {arg}] {analysis}")
                context_manager.add_message("assistant", f"I've analyzed the image. {analysis[:100]}...")
                return True, f"Image analysis complete:\n{analysis}"
            except Exception as e:
                return True, f"Error analyzing image: {str(e)}"
        
        elif command == "exit":
            return False, "Goodbye!"
        
        else:
            return True, f"Unknown command: /{command}. Type /help for available commands."