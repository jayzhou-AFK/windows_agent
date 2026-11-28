#网页端前的测试
from openai import OpenAI
from memory_book import MemoryBook
from dotenv import load_dotenv
load_dotenv()
import os
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),base_url="https://api.deepseek.com")
memory_book = MemoryBook("你是一名助手,回答简洁一点",10)
#测试函数
def chat(user_input):
    memory_book.add("user",user_input)
    #获取记忆信息
    get_memory=memory_book.get_memory_info()
    print(f"现在已经获得了{len(get_memory)}条记忆信息")
    resp=client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=get_memory
    )
    rely=resp.choices[0].message.content
    memory_book.add("assistant",rely)
    print("AI:",rely)


