from langchain.chat_models import init_chat_model
#调用阿里云百炼模型里的deepseek
from langchain_openai import ChatOpenAI
from langchain_deepseek import ChatDeepSeek

from env_utils import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DP_API_KEY, DP_BASE_URL

# llm = ChatOpenAI(
#     model_name = "deepseek-r1-0528",
#     temperature = 1.3,
#     api_key = DEEPSEEK_API_KEY,
#     base_url = DEEPSEEK_BASE_URL,
# )

#
# llm = ChatDeepSeek(
#     model_name = "qwen-plus",
#     temperature = 1.3,
#     api_key = DEEPSEEK_API_KEY,
#     api_base = DEEPSEEK_BASE_URL,
# )
# llm = init_chat_model(
#     model = "qwen-plus",
#     model_provider="openai",
#     api_key = DEEPSEEK_API_KEY,
#     base_url = DEEPSEEK_BASE_URL,
# )
llm = ChatDeepSeek(
    model = "deepseek-reasoner",
    api_key = DP_API_KEY,
    base_url = DP_BASE_URL,
)

