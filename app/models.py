from typing import Literal

from pydantic import BaseModel, Field

class Ticket(BaseModel):
    title: str = Field(description='Это: Заголовок обращения, пиши его понятно для it отдела по устранению неполадок', min_length=10)
    priority: Literal["low", "medium", "high", "critical",] = Field(description='Это уровень с которым проблема блокирует работу сотрудника')
    tags: list[str] = Field(description='Список строк не больше 3 штук', max_length=3)
    summary: str = Field(description='Одно предложение', min_length=10)
