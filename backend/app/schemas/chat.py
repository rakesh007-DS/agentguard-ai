from typing import Literal

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=20000)


class ChatRequest(BaseModel):
    provider: Literal["groq", "openrouter"]
    model: str = Field(min_length=1, max_length=200)
    messages: list[Message] = Field(
        min_length=1,
        max_length=50
    )


class AutoChatRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        max_length=20000
    )
