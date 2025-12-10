from agent.my_llm import llm

resp = llm.invoke("请用三句话介绍机器学习的概念")
print(type(resp))
print(resp)

# for chunk  in llm.stream("请用三句话介绍机器学习的概念"):
#     print(chunk.content)
