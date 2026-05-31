import os
import sys
import subprocess
import json
from app.exceptions import InvalidArguments
from openai.types.chat import ChatCompletionMessageFunctionToolCall
from openai.types.chat import ChatCompletionMessageCustomToolCall

import logging

logger = logging.getLogger(__name__)

ToolCallType = ChatCompletionMessageCustomToolCall | ChatCompletionMessageFunctionToolCall

SAFE_MODE = os.getenv('SAFE_MODE', default='false').lower() == 'true'

class Functions:
    READ = 'Read'
    Write = 'Write'
    Bash = 'Bash'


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
    {
        'type': 'function',
        'function': {
            'name': Functions.Bash,
            'description': 'Execute a shell command',
            'parameters': {
                'type': 'object',
                'required': ['command'],
                'properties': {'command': {'type': 'string', 'description': 'The command to execute'}},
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


def process_bash_command(tool_call: ToolCallType) -> str:
    parsed = _parse_tool_call(tool_call)
    command = parsed.get('command')
    if not command:
        raise InvalidArguments()
    if SAFE_MODE:
        print(f'about to run command:\n{command}')
        print('continue? y/n')
        response = input()
        if response != 'y':
            sys.exit(1)
    result = subprocess.run(command, capture_output=True, text=True, check=False, shell=True)
    print('stdout:')
    print(result.stdout)
    return json.dumps(
        {
            'stdout': result.stdout,
            'stderr': result.stderr,
            'return_code': result.returncode,
        }
    )


def process_tool_call(tool_call: ToolCallType):
    logger.debug(f'Processing tool call: {tool_call.function.name=} {tool_call.function.arguments}')
    if tool_call.function.name == Functions.READ:
        return process_read(tool_call)
    if tool_call.function.name == Functions.Write:
        return process_write(tool_call)
    if tool_call.function.name == Functions.Bash:
        return process_bash_command(tool_call)
