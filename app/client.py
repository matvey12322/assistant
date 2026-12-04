import os
from app.models import Ticket
from pydantic import ValidationError

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
)

def call(text: str):
    resp = client.responses.create(
        model=os.getenv("LLM_MODEL"),
        input=[{"role": "user", "content": text}],
    )

    content = resp.output_text
    usage = resp.usage
    return content, usage

def call_with_stream(text: str):
    stream = client.responses.create(
        model=os.getenv("LLM_MODEL"),
        input=[{"role": "user", "content": text}],
        stream = True
    )

    return stream

class ExtractError(Exception):
    pass

def extract(text: str):

    if len(text.strip()) == 0:
        raise ExtractError("Пустая заявка")

    err = ""
    last_answer = ""

    for i in range(2):
        if i == 0:
            user_input = [{"role": "user", "content": text}]
        else:
            user_input = [{"role": "user", "content": text}, {"role": "assistant", "content": last_answer}, {"role": "user", "content": err + " исправь ошибку"}]
        resp = client.responses.create(
            model=os.getenv("LLM_MODEL"),
            input=user_input,
            text ={
                "format": {
                    "type": "json_schema",
                    "name": "ticket",
                    "schema": Ticket.model_json_schema()
                }
            }
        )
        try:
            ticket = Ticket.model_validate_json(resp.output_text)
            return ticket
        except ValidationError as exc:
            err = str(exc)
            last_answer = resp.output_text

    raise ExtractError("Не получилось извлечь json")