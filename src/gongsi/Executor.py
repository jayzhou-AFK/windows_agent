import json
from openai import OpenAI
import os
from dotenv import load_dotenv
from tools.tools import tools_chemra,get_weather,read_file_txt
from safe_fill import safe_fill
load_dotenv()

client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),base_url="https://api.deepseek.com")
#创建工具清单
MAP={"get_weather":get_weather,"read_file_txt":read_file_txt}
def Executor(user_input,Plan):
    #获取到秘书的步骤计划
    if isinstance(Plan, dict):  # 兼容字典格式
        step_text = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(Plan["steps"]))
    else:  # 如果是列表
        step_text = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(Plan))
    messages = [
        {"role": "system",
         "content": "你是执行者。按步骤调用工具完成任务。注意：只要工具已经成功返回了结果，你就【必须】立刻根据结果用中文总结回答用户，绝对不要重复调用同一个工具！步骤为空就直接聊天。"},
        {"role": "user", "content": f"需求：{user_input}\n步骤：\n{step_text}"}
    ]
    logs=[]
    #执行Agent防止循环次数过多
    for i in range(5):
        print("发给大模型的话")
        for m in messages:
            print(m)
        resp,ok,err=safe_fill(client.chat.completions.create,
            model="deepseek-v4-pro",
            messages=messages,
            tools=tools_chemra,
            tool_choice="auto",
        )
        if not ok:
            return {"answer":"抱歉,我暂时联系不上秘书,请稍后再试","logs":logs,"error":err}
        rely=resp.choices[0].message
        if not rely.tool_calls:
            return {"answer":rely.content,"logs":logs}
        messages.append(rely)
        for tc in rely.tool_calls:
            fun_name=tc.function.name
            try:
                fun_agrs=json.loads(tc.function.arguments)
            except:
                args={}
                logs.append(f"参数解析失败,跳过{fun_name}")
                continue
            try:
                # 获取函数并执行
                if fun_name in MAP:
                    result = MAP[fun_name](**fun_agrs)
                else:
                    result = "未知工具"

                # 必须转成字符串！
                result_str = str(result)

                # 【关键补丁】强制告诉模型：这已经是最终结果，不要再调了
                logs.append(f"工具{fun_name},返回结果：{result_str[:30]}...")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": f"【系统提示：工具已经执行完毕，结果如下，请直接总结回复】\n{result_str}"
                })
            except Exception as e:
                logs.append(f"工具{fun_name},返回失败：{e}")
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": f"工具执行报错：{e}，请直接告诉用户失败了。"
                })



