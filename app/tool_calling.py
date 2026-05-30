import json
from app.exceptions import InvalidArguments
from openai.types.chat import ChatCompletionMessageFunctionToolCall
from openai.types.chat import ChatCompletionMessageCustomToolCall

import logging

logger = logging.getLogger(__name__)

ToolCallType = ChatCompletionMessageCustomToolCall|ChatCompletionMessageFunctionToolCall



def process_read(tool_call: ToolCallType):
    if not tool_call.function.arguments:
        raise InvalidArguments()
    parsed = json.loads(tool_call.function.arguments)
    if not parsed:
        raise InvalidArguments()
    file_path = parsed.get('file_path')
    if not file_path:
        raise InvalidArguments()
    with open(file_path, 'r') as f:
        return f.read()

def process_tool_call(tool_call: ToolCallType):
    logger.debug(f'Processing tool call: {tool_call.function.name=} {tool_call.function.arguments}')
    return process_read(tool_call)
