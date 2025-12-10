import os

import requests
from langchain.agents import create_agent
from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_core.tools import tool

from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from agent.my_llm import llm  # 确保你的 LLM 支持 tool calling

# ============================
# 1. 扩展工具集（新增 + 原有）
# ============================
serpapi = os.getenv("SERPAPI_API_KEY")
@tool
def search_order(order_id: str):
    """查询订单状态。输入参数为订单号（如 ORDER_888）。"""
    mock_db = {
        "ORDER_888": {"status": "运输中", "location": "北京市海淀区中转站"},
        "ORDER_999": {"status": "已签收", "location": "上海市浦东新区"},
    }
    info = mock_db.get(order_id)
    if info:
        return f"订单 {order_id} 当前状态为：{info['status']}，最新位置：{info['location']}。"
    return "未找到该订单，请确认订单号是否正确。"

@tool
def check_return_policy():
    """查询退换货政策"""
    return "我们支持7天内无理由退货（商品需未拆封、不影响二次销售），因质量问题可30天内免费换新，运费由平台承担。"

@tool
def estimate_delivery_time(origin: str, destination: str):
    """估算物流送达时间（天数）"""
    # 模拟简单逻辑
    if "北京" in origin and "上海" in destination:
        return "预计2天内送达。"
    elif "上海" in origin and "广州" in destination:
        return "预计3天内送达。"
    return "跨区快递，预计3-5天送达。"

@tool
def contact_customer_service():
    """提供人工客服联系方式"""
    return "📞 人工客服热线：400-123-4567，服务时间：每日 9:00 - 21:00。您也可以在APP内点击【在线客服】获取帮助。"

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

tools = [search_order, check_return_policy, estimate_delivery_time, contact_customer_service,web_search]
# ============================
# 2. 设置持久化内存（支持多轮对话）
# ============================
memory = MemorySaver()  # 将状态保存在内存中（可用于会话级记忆）

# ============================
# 3. 自定义 System Prompt（更具引导性）
# ============================
system_prompt = """
你是一位专业的电商客服助手，名字叫「小易」。
你的任务是：准确理解用户问题，合理调用工具，以友好、简洁的方式回复客户。

请遵守以下原则：
1. 必须始终通过调用工具来获取信息，不要凭空编造。
2. 工具返回的结果要用自然语言重新组织，不能直接返回原始数据。
3. 如果用户的问题不明确，主动追问细节（例如：“请问您的订单号是多少？”）。
4. 对于超出能力范围的问题，引导至人工客服。
5. 回复语气要亲切，适当使用表情符号增加亲和力 😊
6.当遇到需要实时信息（如天气、新闻、股票）时，请务必使用 my_web_search 工具进行搜索,请用中文总结搜索结果回答用户。
可用工具说明：
- search_order: 查询订单状态，需要 order_id
- check_return_policy: 查询退换货政策
- estimate_delivery_time: 估算从某地到某地的物流时间
- contact_customer_service: 获取人工客服方式
- my_web_search: 联网查询
"""

# ============================
# 4. 创建 Agent Graph
# ============================
# 使用 create_agent 构建基础 React Agent（自动包含 tools_router）
agent = create_agent(
    llm,
    tools=tools,
    system_prompt=system_prompt,
    # 可选：指定 prompt_template 类型（取决于你用的是 ChatPromptTemplate 还是字符串）
)




