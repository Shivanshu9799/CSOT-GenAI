# Week 1 Submission

## What I Built

For this assignment, I built a simple terminal chatbot using OpenRouter and the OpenAI SDK.

The chatbot can hold a conversation across multiple turns by storing the chat history and sending it with every API call.

---

## Features Implemented

* API key loaded from a `.env` file
* Multi-turn conversation support
* User can choose a model before starting
* `exit` / `quit` command to stop the chat
* ChatAgent class to organize the code
* Rolling buffer to keep only the most recent conversation turns
* `/reset` command to clear chat history
* `/tokens` command to view token usage

---

## How It Works

The chatbot stores all messages in a list.

Whenever the user sends a new message, the entire conversation history is sent to the model. This helps the model remember previous parts of the conversation.

I also added a limit on the number of stored turns so that the history does not keep growing forever.



## Files Submitted

* chatbot.py
* SUBMISSION.md
* .gitignore

The API key is stored in a local `.env` file and is not included in the repository.
