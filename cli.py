#!/usr/bin/env python3
"""
UdaPlay Chat CLI

Interactive command-line interface for the UdaPlay Game Research Agent.
Ask questions about video games and get answers from the RAG database
or web search fallback.

Usage:
    python cli.py

Prerequisites:
    - Run Udaplay_01_solution_project.ipynb first to populate ChromaDB
    - Set OPENAI_API_KEY and TAVILY_API_KEY in .env file
"""

import sys


def print_welcome():
    """Display welcome banner and instructions."""
    print()
    print("🎮 UdaPlay - Game Research Agent CLI")
    print("=" * 40)
    print("Ask me anything about video games!")
    print("Type /help for available commands.")
    print()


def print_help():
    """Display available commands."""
    print()
    print("📖 Available Commands:")
    print("-" * 40)
    print("  /help              Show this help message")
    print("  /reset             Clear conversation history")
    print("  /recommend <game>  Find games similar to <game>")
    print("  /quit or /exit     Exit the CLI")
    print()
    print("Or just type a question about video games!")
    print()


def handle_recommend(game_title: str):
    """
    Handle the /recommend command.

    Args:
        game_title: Title of the game to find similar games for
    """
    from game_agent import recommend_similar

    if not game_title.strip():
        print("\n⚠️  Please specify a game title.")
        print("   Example: /recommend Elden Ring\n")
        return

    result = recommend_similar(game_title.strip())

    if result.get("error"):
        print(f"\n⚠️  {result['error']}\n")
        return

    print(f"\n🎯 Games similar to {result['source_game']} ({result['source_genre']}):")
    print()

    for i, rec in enumerate(result['recommendations'], 1):
        print(f"  {i}. {rec['title']}")
        print(f"     Developer: {rec['developer']}")
        print(f"     Similarity: {rec['similarity_score']:.0%}")
        print(f"     Reason: {rec['reason']}")
        print()


def handle_command(cmd: str, agent) -> bool:
    """
    Handle slash commands.

    Args:
        cmd: The command string (e.g., "/help" or "/recommend Elden Ring")
        agent: The GameAgent instance

    Returns:
        True if should exit the CLI, False otherwise
    """
    parts = cmd.split(maxsplit=1)
    command = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    if command in ("/quit", "/exit"):
        return True

    elif command == "/help":
        print_help()

    elif command == "/reset":
        agent.reset_conversation()
        print("\n✓ Conversation reset. Starting fresh!\n")

    elif command == "/recommend":
        handle_recommend(arg)

    else:
        print(f"\n⚠️  Unknown command: {command}")
        print("   Type /help for available commands.\n")

    return False


def main():
    """Main entry point for the CLI."""
    # Import here to catch initialization errors early
    try:
        from game_agent import GameAgent
    except EnvironmentError as e:
        print(f"\n❌ Environment Error: {e}")
        print("\nPlease ensure your .env file contains:")
        print("  OPENAI_API_KEY=sk-your-key-here")
        print("  TAVILY_API_KEY=tvly-your-key-here\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Failed to initialize agent: {e}")
        print("\nMake sure you've run Notebook 1 first to populate ChromaDB.\n")
        sys.exit(1)

    # Initialize agent
    agent = GameAgent()

    # Display welcome message
    print_welcome()

    # Main REPL loop
    while True:
        try:
            user_input = input("🎮 > ").strip()

            # Handle empty input
            if not user_input:
                continue

            # Handle slash commands
            if user_input.startswith("/"):
                should_exit = handle_command(user_input, agent)
                if should_exit:
                    print("\n👋 Thanks for using UdaPlay! Goodbye!\n")
                    break
                continue

            # Process query through agent
            print("\n⏳ Thinking...\n")
            response = agent.query(user_input)
            print(response.format_output())
            print()

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error processing query: {e}")
            print("   Please try again.\n")


if __name__ == "__main__":
    main()
