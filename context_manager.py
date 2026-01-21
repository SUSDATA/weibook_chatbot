class ContextManager:
    """
    Manages the conversation context for the chatbot.
    Implements a sliding window strategy for context overflow.
    --------------------------------------------------------------------
    Decisión Implementada: Ventana Deslizante (Sliding Window) basada en recuento de mensajes.

    Razones para esta elección:
    
    1. Simplicidad y Predictibilidad (Principio KISS):
       - Para una prueba técnica con límite de tiempo, la complejidad de contar tokens en tiempo real
       (usando librerías como `tiktoken`) añade overhead de desarrollo y procesamiento.
       - Un límite basado en un número fijo de mensajes es simple de implementar, y me permitio depurar y explicar mas rapidamente.

       - La estrategia "mantener primeros N mensajes" prioriza el prompt del sistema y el inicio
         de la conversación, pero puede perder detalles recientes cruciales.
       - La estrategia "mantener últimos N mensajes" prioriza la inmediatez, pero puede hacer que el
         bot "olvide" su identidad o el tema central de la conversación.
       - NUESTRA IMPLEMENTACIÓN (Sliding Window Híbrido):
         * SIEMPRE se conserva el primer mensaje (rol 'system') para mantener la identidad del asistente.
         * Se elimina el par de mensajes 'user'/'assistant' MÁS ANTIGUO cuando se excede el límite.
         * Esto garantiza que la conversación mantenga coherencia en el corto plazo y conserve su objetivo.

       - Asumiendo un promedio conservador de ~200 tokens por mensaje, un límite de 10 mensajes
         se mantiene muy por debajo del límite de la API (~2000 tokens), proporcionando un colchón de seguridad.
       - Esta aproximación evita errores de "context length exceeded" de la API y es más rápida que
         calcular tokens para cada interacción.

    Mejora para un Entorno de Producción (TO CONTINUE):
    - Integrar la librería `tiktoken` de OpenAI para contar tokens con precisión.
    - Implementar una estrategia híbrida: cuando se acerque al límite (ej: 3500 tokens),
      comprimir mensajes antiguos mediante un resumen generado por la misma API.
    - Permitir configuraciones diferentes por modelo (gpt-4o-mini tiene contexto de 128k tokens).
    """
    def __init__(self, system_message="You are a helpful assistant.", max_messages=10):
        # A safe message count limit to approximate token limits
        self.max_messages = max_messages
        # The conversation history, starting with the system prompt
        self.conversation_history = [{"role": "system", "content": system_message}]

    def add_message(self, role, content):
        """Adds a message to the conversation history and applies sliding window if needed."""
        self.conversation_history.append({"role": role, "content": content})
        self._apply_sliding_window()

    def get_context(self):
        """Returns the full conversation history for the API."""
        return self.conversation_history

    def clear_context(self):
        """Clears the conversation history, keeping only the system message."""
        self.conversation_history = [self.conversation_history[0]]

    def get_history_info(self):
        """Returns basic info about the conversation (for /history command)."""
        user_msgs = sum(1 for msg in self.conversation_history if msg["role"] == "user")
        assistant_msgs = sum(1 for msg in self.conversation_history if msg["role"] == "assistant")
        return {
            "total_messages": len(self.conversation_history) - 1,  # Exclude system
            "user_messages": user_msgs,
            "assistant_messages": assistant_msgs,
            "system_message": self.conversation_history[0]["content"][:50] + "..."
        }

    def _apply_sliding_window(self):
        """
        Sliding Window Strategy (80/20 approach):
        - Always keep the system message (index 0).
        - If we exceed max_messages, remove the oldest user/assistant pair.
        - This is a simple, predictable way to manage context limits.
        """
        # We count total messages *including* the system message
        while len(self.conversation_history) > self.max_messages:
            # Find and remove the oldest non-system message pair
            # Look for the first user message after system
            for i in range(1, len(self.conversation_history)):
                if self.conversation_history[i]["role"] == "user":
                    # Try to remove this user message and the assistant response after it
                    if i + 1 < len(self.conversation_history) and self.conversation_history[i + 1]["role"] == "assistant":
                        del self.conversation_history[i:i+2]  # Remove pair
                    else:
                        del self.conversation_history[i]  # Remove single user message
                    break  # Restart the check after removal
