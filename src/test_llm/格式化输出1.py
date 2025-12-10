from pydantic import BaseModel, Field

from agent.my_llm import llm


class Movie(BaseModel):
    title: str = Field(...,description="The title of the movie")
    year: int = Field(...,description="The year of the movie")
    director: str = Field(...,description="Director of the movie")
    rating: float = Field(...,description="The rating of the movie")

model_with_structure = llm.with_structured_output(Movie)
# model_with_structure = llm.with_structured_output(Movie,include_raw=True)
print(model_with_structure.invoke("提供电影《山村老尸》的信息"))