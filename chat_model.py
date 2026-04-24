from email import message
from venv import create
from colorama import init
from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_core.output_parsers import SimpleJSONOutputParser


load_dotenv(override=True)

API_KEY=os.getenv("BAILIAN_API_KEY")
BASE_URL=os.getenv("BAILIAN_BASE_URL")
# API_KEY=os.getenv("DEEPSEEK_API_KEY")
# BASE_URL=os.getenv("DEEPSEEK_BASE_URL")
# API_KEY=os.getenv("ModelScape_API_KEY")
# BASE_URL=os.getenv("ModelScape_BASE_URL")

# model=ChatDeepSeek(model_name="deepseek-r1",api_key=API_KEY, api_base=BASE_URL)
'''
使用init_chat_model()初始化模型匹配到deepseek时会强制将请求发送到官网端口，
覆盖使用的url，导致无法识别第三方的api。所以使用第三方deepseek模型时直接启用ChatDeepSeek/ChatOpenAI（非思考模型）
'''
model=init_chat_model(api_key=API_KEY, base_url=BASE_URL,model="deepseek-r1",model_provider="openai")
# model=init_chat_model(api_key=API_KEY, base_url=BASE_URL,model="deepseek-chat")

'''
init_chat_model()初始化的模型可以进行速率限制：
'''
# RateLimiter=InMemoryRateLimiter(
#     request_per_minute=0.1,#每10s允许一次请求
#     check_every_n_second=0.1,#每0.1s检查一次是否允许发送请求
#     max_bucket_size=100#最大突发请求与数量
#     )
# model=init_chat_model(
#     api_key=API_KEY, 
#     base_url=BASE_URL,
#     model="deepseek-r1",
#     model_provider="openai",
#     rate_limiter=RateLimiter)

'''
invoke的使用：
输入可以是字符串，也可以是消息列表,阻塞式调用，生成完整响应再输出，一般中间过程使用invoke
'''
# response=model.invoke("你好")
# print(type(response))
# print(response)

'''
.stream()的使用：
逐个token输出，返回的是一个迭代器，这是一个同步的方法，一次只用处理一个用户的输入信息
'''
# response=qwen_model.stream("请介绍一下你自己")
# for chunk in response:
#     print(chunk.content,end="",flush=True)

'''
.astream()的使用：
是异步方法，一次处理多个用户的输入信息，例如创建一个聊天机器人，同时有几百个用户传入信息
'''
# import asyncio
# async def get_response():
#     response=qwen_model.astream("请介绍一下你自己")
#     async for chunk in response:
#         print(chunk.content,end="",flush=True)

# asyncio.run(get_response())
'''
async for 是异步迭代器的语法，它只能在 async def 定义的异步函数内部使用，所有的异步函数都必须在事件循环中执行
asyncio.run() 是一个事件循环，用于创建一个事件/协程，运行函数（在遇到 await 时挂起当前协程，转去执行其他就绪的协程）销毁协程
多个用户同时调用聊天机器人，不会启动多个事件循环，而是一个事件循环同时“管”成百上千个协程
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from langchain.chat_models import init_chat_model

app = FastAPI()
model = init_chat_model("openai:gpt-4o-mini")

async def generate_response(prompt: str):
    async for chunk in model.astream(prompt):
        yield chunk.content

@app.post("/chat")
async def chat(prompt: str):
    return StreamingResponse(generate_response(prompt), media_type="text/plain")
每个用户发来的 /chat 请求，都会在这个同一个事件循环中创建一个新的协程 generate_response
当 model.astream() 等待 OpenAI API 返回数据块时，该协程被挂起，事件循环立即去处理其他用户的请求
API 数据到达后，事件循环恢复该协程，把数据块流式返回给对应的用户
'''

'''
多进程、多线程、多协程的区别：
多进程：利用多核cpu并行计算，操作系统切换抢占。一个进程可以包含n个线程，占用的资源多，适合cpu密集型任务（cup使用较多）
多线程：相比进程共享堆内存，独立栈，占用资源少，操作系统切换抢占。一个线程可以包含n个协程，即使在多核处理器上同一时刻只能有一个线
       程在跑（cpu，IO切换），适合IO密集型任务
多协程：自行切换（await），内存占用少，切换开销少，适合IO密集型任务
'''

''' 
结构化输出结果:
.with_structured_output()不是所有模型都支持
对于不支持的模型，使用解析器进行格式化输出,但解析器要搭配提示词使用。适用所有的模型
'''
##pydantic进行结构化输出构造
# class Movie(BaseModel):
#     title: str=Field(..., description="The title of the movie")
#     year: int=Field(..., description="The year the movie was released")
#     rating: float=Field(..., description="The rating of the movie")

# model=model.with_structured_output(Movie)
# response=model.invoke("介绍一下今年口碑最好的电影")
# print(type(response))
# print(response)

'''
使用工具：
'''
# #创建工具函数
# @tool
# def get_weather(city:str):
#     '''
#     获取指定城市天气
#     Args:
#         city (str): 城市名称

#     Returns:
#         str: 天气信息
#     '''
#     if city=="北京":
#         return "北京的天气是晴天,25℃"
#     elif city=="上海":
#         return "上海的天气是阴天,17℃"

# @tool
# def get_stock_price(stock_name:str):
#     '''
#     获取指定股票的股票价格
#     Args:
#         stock_code (str): 股票名称

#     Returns:
#         str: 股票价格
#     '''
#     return f"{stock_name}的股票价格是100"

# #将工具函数和模型连接起来
# model=model.bind_tools([get_weather,get_stock_price])

# #创建消息列表，让模型能根据返回的toolmessage来调用工具函数（因为模型接受的消息不能以toolmessage开头）
# messages=[]
# messages.append(HumanMessage(content="比较一下北京和上海的天气"))


# while True:
#     #返回大模型调用工具的请求
#     response=model.invoke(messages)
#     messages.append(response)
#     #根据请求调用函数将调用的结果(toolmessage)返回大模型，并将消息手动组合
#     if response.tool_calls:
#         for tool_call in response.tool_calls:
#             if tool_call['name'] == 'get_weather':
#                 tool_response=get_weather.invoke(tool_call)
#                 messages.append(tool_response)
#             elif tool_call['name'] == 'get_stock_price':
#                 tool_response=get_stock_price.invoke(tool_call)
#                 messages.append(tool_response)
    
#     else:
#         break


# print(messages)
# print(response)


'''
使用agent实现工具调用
'''
#大模型和agent的区别：大模型绑定了工具之后只会告诉要调用什么工具，但不是去执行，agent可以
#创建工具函数
@tool
def get_weather(city:str):
    '''
    获取指定城市天气
    Args:
        city (str): 城市名称

    Returns:
        str: 天气信息
    '''
    if city=="北京":
        return "北京的天气是晴天,25℃"
    elif city=="上海":
        return "上海的天气是阴天,17℃"

@tool
def get_stock_price(stock_name:str):
    '''
    获取指定股票的股票价格
    Args:
        stock_code (str): 股票名称

    Returns:
        str: 股票价格
    '''
    return f"{stock_name}的股票价格是100"

agent=create_agent(
    model=model, 
    tools=[get_weather,get_stock_price],
    )

#一定是messages，不能是message
response=agent.invoke({"messages":[{"role":"user","content":"比较一下北京和上海的天气"}]})

print(response)
