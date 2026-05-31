import os

from .tool_calling import process_tool_call, TOOLS

from openai import OpenAI


API_KEY = os.getenv('OPENROUTER_API_KEY')
BASE_URL = os.getenv('OPENROUTER_BASE_URL', default='https://openrouter.ai/api/v1')
# gemma4:26b
AI_MODEL = os.getenv('AI_MODEL', default='anthropic/claude-haiku-4.5')

if not API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY is not set")


def agent_loop(query: str) -> str:
    messages = [{'role': 'user', 'content': query}]
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    while True:
        chat = client.chat.completions.create(
            model=AI_MODEL,
            messages=messages,
            tools=TOOLS,
        )

        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError('no choices in response')

        choice = chat.choices[0]
        messages.append(choice.message.model_dump(mode='json'))

        if choice.message.tool_calls:
            for tool_call in choice.message.tool_calls:
                tool_call_result = process_tool_call(tool_call)
                messages.append(
                    {
                        'role': 'tool',
                        'tool_call_id': tool_call.id,
                        'content': tool_call_result,
                    }
                )
        else:
            return chat.choices[0].message.content or ''
