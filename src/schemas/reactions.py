from pydantic import BaseModel


class ReactionOut(BaseModel):
    emoji: str
    count: int
