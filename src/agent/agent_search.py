import os

import requests
from langchain.agents import create_agent
from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_core.tools import tool

from agent.my_llm import llm
serpapi = os.getenv("SERPAPI_API_KEY")

@tool("my_web_search")
def web_search(query: str) -> str:
    """
    互联网搜索工具，可以公开搜索所有信息
    Args:
        query:需要联网查询的信息
    Returns:
        返回搜索信息的结果，该文本是一个字符串
    """
    if not serpapi:
        return "SerpAPI API Key 未配置，请设置环境变量 SERPAPI_API_KEY"
    url = "https://www.serpapi.com/search"
    params = {
        "q": query,
        "key": serpapi,
    }
    try:
        resp = requests.get(url, params=params,timeout=10).json()
    except Exception as e:
        return f"搜索失败：{e}"
    # 从搜索结果中抽取 title + snippet
    organic_results = resp.get("organic_results", [])
    if not organic_results:
        return "没有找到相关结果。"

    summaries = []
    for item in organic_results[:3]:  # 只取前三条
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        summaries.append(f"标题：{title}\n摘要：{snippet}")

    return "\n\n---\n".join(summaries)

# @tool("my_web_search",description="互联网搜索工具，可以公开搜索所有信息")
# def web_search(query: str) -> str:
#     pass
#定义提示词
system_prompt = """
请遵守以下原则：
你是一个专业的联网搜索助手。
当遇到不知道的问题或需要实时信息（如天气、新闻、股票）时，请务必使用 SerpApi 工具进行搜索。
请用中文总结搜索结果回答用户。
"""
# #加载serpapi工具
# tools = load_tools(["serpapi"])
#
# agent = create_agent(llm,tools,system_prompt=system_prompt)
if __name__ == '__main__':
    print(web_search.invoke("今天是几号?"))
