import os
import streamlit as st
import json
from tools.tools import get_weather,read_file_txt,tools_chemra
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
#网页标题
st.set_page_config(page_title="智能助手", page_icon="🤖")
#主标题
st.title("AI助手小智")
#初始化记录
if "msg" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": "你的名字叫小智,可以帮忙查询天气和读取本地txt文件功能,是一名网页AI助手"}]
#设置网页链接端
client=OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),base_url="https://api.deepseek.com")
#设置哪些话可以呈现
for msg in st.session_state.messages:
    if msg["role"]=="system":
        continue
    if msg["role"]=="tool":
        continue
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
#底部输出
if user_input:=st.chat_input("请输入你的问题："):
    st.session_state.messages.append({"role":"user","content":user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    #调用大模型来思考
    with st.chat_message("assistant"):
        with st.spinner("小智正在思考中"):
            response=client.chat.completions.create(
                model="deepseek-chat",
                messages=st.session_state.messages,
                tool_choice="auto",
                tools=tools_chemra
            )
            new_res=response.choices[0].message#模型是否调用工具的意图
            #判断模型是否调用工具
        if new_res.tool_calls:
            st.session_state.messages.append(new_res.model_dump())#添加到有无意图
            for tool_call in new_res.tool_calls:
                func_name=tool_call.function.name
                func_agr=json.loads(tool_call.function.arguments)
                st.write("小智正在调用工具中",func_name)
                if func_name=="get_weather":
                    result=get_weather(**func_agr)
                elif func_name=="read_file_txt":
                    result=read_file_txt(**func_agr)
                else:
                    result=f"调用了未知工具,不清楚"
                if not isinstance(result, str):
                    result = json.dumps(result, ensure_ascii=False)
                st.session_state.messages.append({"role":"tool","tool_call_id":tool_call.id,"content":result})
                st.write("小智调用工具完成，请稍等...")
            #调用工具后重新询问大模型
            with st.spinner("正在整理结果"):
                response=client.chat.completions.create(
                    model="deepseek-chat",
                    messages=st.session_state.messages,
                    tools=tools_chemra
                )
                new_res=response.choices[0].message.content #模型重新思考后的回复
            st.markdown(new_res)
            st.session_state.messages.append({"role":"assistant","content":new_res})
        else:
            rely=new_res.content
            st.markdown(rely)
            st.session_state.messages.append({"role":"assistant","content":rely})




