import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
#设置网页标题
st.set_page_config(page_title="网页聊天机器人", page_icon="🤖")
st.title("智能助手小智")
#后端机器人设置
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),base_url="https://api.deepseek.com")
#创建历史聊天记录框（初始化）
if "messages" not in st.session_state: #-->在公共储物箱st.session_state中查找有没有叫messages的仓库,没有的话就新建一个,有的话就拿到这个仓库
    st.session_state.messages=[{"role":"system","content":"你的名字叫小智,是一名人工智能助手，需要帮助用户解决他们的问题。"}]
#将信息呈现在网页端上
for message in st.session_state.messages:
    if message["role"]=="system":
        continue
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
#设置用户输入
if prompt:=st.chat_input("请输入你要询问的问题:"):
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    #设置问答机器人
    with st.chat_message("assistant"):
        print("小智正在思考中....")
        responder=client.chat.completions.create(
            model="deepseek-v4-pro",
            messages=st.session_state.messages
        )
        new_res=responder.choices[0].message.content
        st.session_state.messages.append({"role":"assistant","content":new_res})
    st.markdown(new_res)




