from pydantic import BaseModel
class RecommendationInput(BaseModel):
    name: str
    alias: str
    type: str
    origin: str
    alcohol_content: str
    description: str
    region: str