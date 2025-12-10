from langchain_core.output_parsers import SimpleJsonOutputParser
from langchain_core.prompts import ChatPromptTemplate

from agent.my_llm import llm

#创建聊天提示模板，要求模型以特定格式回答问题
prompt = ChatPromptTemplate.from_template(
    "尽你所能中文回答用户问题" #基本指令
    '你必须始终输出一个包含"title","year","director","rating"键的Json对象'
    "{question}" #用户的问题
)
chain = prompt | llm | SimpleJsonOutputParser()  #"|":管道符，始终将符号左边的输出进符号右边
resp = chain.invoke({"question":"提供电影《功夫熊猫》的详细信息"})
print(resp)