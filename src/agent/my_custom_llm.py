from langchain_core.language_models import BaseChatModel


class BaiLianModel(BaseChatModel):
    model_name:str = "deepseek-v3.2"