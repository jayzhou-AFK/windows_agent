import json
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
from safe_fill import safe_fill
import os
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),base_url="https://api.deepseek.com")
Plan_prompt="""你是任务规划者，只拆步骤，不动手。
可用工具：get_weather(city)、read_local_file(file_path)。

【输出格式】必须且只能返回如下JSON（不要用markdown代码块包裹）：
{"steps": ["步骤1描述", "步骤2描述"]}

如果需要多步，就把动作拆开。
例如用户说：北京天气怎么样，顺便看下 D:/备忘.txt 写了啥
你应该返回：{"steps": ["查询北京天气", "读取 D:/备忘.txt 文件"]}

如果不需要工具，返回：{"steps": []}

不要输出任何解释、不要输出"调用xxx"这样的伪代码，只输出可读的动作描述。"""
def Planner(user_input):
    res,ok,err=safe_fill(
        client.chat.completions.create,
        model="deepseek-v4-pro",
        messages=[
            {"role": "system", "content": Plan_prompt},
            {"role": "user", "content": user_input}
        ],
        response_format={"type": "json_object"}
    )
    if not ok:
        #带着错误信息返回,不报异常
        return {"steps": [], "error": err}
    raw = res.choices[0].message.content
    try:
        parsed_json=json.loads(raw)
        return {"steps": parsed_json.get("steps", []), "error": None}
    except json.JSONDecodeError:
        start,end=raw.find("{"),raw.rfind("}")
        if start!=-1 and end!=-1:
            try:
                return {"steps": json.loads(raw[start:end+1]).get("steps", []), "error": None}
            except:
                pass
        return {"steps": [], "error": "规划结果解析失败"}
