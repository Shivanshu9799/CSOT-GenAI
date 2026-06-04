
import os
from dotenv import load_dotenv
from openai import OpenAI


AVAILABLE_MODELS = {
    "1": "deepseek/deepseek-v4-flash",
    "2": "meta-llama/llama-3.3-70b-instruct",
    "3": "qwen/qwen3-32b",
}


class ChatAgent:
    def __init__(
        self,
        model: str,
        system_prompt: str = "You are a helpful assistant.",
        max_turns: int = 10,
    ):
        load_dotenv()

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"],
        )

        self.model = model
        self.max_turns = max_turns
        self.last_usage = None

        self.messages = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

    def call_model(self):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
        )

        self.last_usage = response.usage

        return response.choices[0].message.content

    def add_user_message(self, text: str):
        self.messages.append(
            {
                "role": "user",
                "content": text,
            }
        )

    def add_assistant_message(self, text: str):
        self.messages.append(
            {
                "role": "assistant",
                "content": text,
            }
        )

    def reset_history(self):
        system_message = self.messages[0]

        self.messages = [system_message]

    def compact_history(self):
        """
        Simple compaction strategy:
        Keep system prompt + most recent turns.
        """

        if len(self.messages) <= 1:
            return

        system_message = self.messages[0]

        recent_messages = self.messages[-(self.max_turns * 2):]

        self.messages = [system_message] + recent_messages

    def enforce_turn_limit(self):
        """
        Keep only the last N user/assistant turns.
        """

        conversation_messages = self.messages[1:]

        max_messages = self.max_turns * 2

        if len(conversation_messages) > max_messages:
            conversation_messages = conversation_messages[-max_messages:]

            self.messages = [
                self.messages[0]
            ] + conversation_messages

    def print_token_usage(self):
        if self.last_usage is None:
            print("No API calls made yet.")
            return

        print("\nToken Usage")
        print("-" * 30)

        if hasattr(self.last_usage, "prompt_tokens"):
            print("Prompt Tokens:", self.last_usage.prompt_tokens)

        if hasattr(self.last_usage, "completion_tokens"):
            print("Completion Tokens:", self.last_usage.completion_tokens)

        if hasattr(self.last_usage, "total_tokens"):
            print("Total Tokens:", self.last_usage.total_tokens)

        print()


def choose_model():
    print("Available Models:\n")

    for key, model in AVAILABLE_MODELS.items():
        print(f"{key}. {model}")

    while True:
        choice = input("\nSelect model: ").strip()

        if choice in AVAILABLE_MODELS:
            return AVAILABLE_MODELS[choice]

        print("Invalid choice. Try again.")


def run_chatbot():
    model = choose_model()

    agent = ChatAgent(
        model=model,
        system_prompt="You are a helpful assistant.",
        max_turns=10,
    )

    print("\nChat started.")
    print("Commands:")
    print("  exit / quit")
    print("  /reset")
    print("  /tokens")
    print("  /compact\n")

    while True:
        user_input = input("[YOU] ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if user_input == "/reset":
            agent.reset_history()
            print("[SYSTEM] Conversation history cleared.")
            continue

        if user_input == "/tokens":
            agent.print_token_usage()
            continue

        if user_input == "/compact":
            agent.compact_history()
            print("[SYSTEM] History compacted.")
            continue

        agent.add_user_message(user_input)

        try:
            reply = agent.call_model()

            agent.add_assistant_message(reply)

            agent.enforce_turn_limit()

            print(f"\n[MODEL] {reply}\n")

        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    run_chatbot()

