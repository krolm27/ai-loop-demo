import json
from app.exceptions import InvalidArguments
from openai.types.chat import ChatCompletionMessageFunctionToolCall
from openai.types.chat import ChatCompletionMessageCustomToolCall

import logging

logger = logging.getLogger(__name__)

ToolCallType = ChatCompletionMessageCustomToolCall | ChatCompletionMessageFunctionToolCall


class Functions:
    READ = 'Read'
    Write = 'Write'


TOOLS = [
    {
        'type': 'function',
        'function': {
            'name': Functions.READ,
            'description': 'Read and return the contents of a file',
            'parameters': {
                'type': 'object',
                'required': ['file_path'],
                'properties': {
                    'file_path': {
                        'type': 'string',
                        'description': 'The path to the file to read',
                    },
                },
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': Functions.Write,
            'description': 'Write content to a file',
            'parameters': {
                'type': 'object',
                'required': ['file_path', 'content'],
                'properties': {
                    'file_path': {'type': 'string', 'description': 'The path of the file to write to'},
                    'content': {'type': 'string', 'description': 'The content to write to the file'},
                },
            },
        },
    },
]


def _parse_tool_call(tool_call: ToolCallType):
    if not tool_call.function.arguments:
        raise InvalidArguments()
    parsed = json.loads(tool_call.function.arguments)
    if not parsed:
        raise InvalidArguments()
    return parsed


def process_read(tool_call: ToolCallType) -> str:
    parsed = _parse_tool_call(tool_call)
    file_path = parsed.get('file_path')
    if not file_path:
        raise InvalidArguments()
    with open(file_path, 'r') as f:
        return f.read()


def process_write(tool_call: ToolCallType):
    parsed = _parse_tool_call(tool_call)
    file_path = parsed.get('file_path')
    content = parsed.get('content')
    if not file_path or content is None:
        raise InvalidArguments()
    with open(file_path, 'w') as f:
        f.write(content)
    return 'done'


def process_tool_call(tool_call: ToolCallType):
    logger.debug(f'Processing tool call: {tool_call.function.name=} {tool_call.function.arguments}')
    if tool_call.function.name == Functions.READ:
        return process_read(tool_call)
    if tool_call.function.name == Functions.Write:
        return process_write(tool_call)
