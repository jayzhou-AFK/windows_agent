import os
def get_weather(city:str):
    """"获取相应城市的温度情况"""
    city_ob={
        "北京":{"temperature":"20℃","weather":"晴天","wind":"无风"},
        "上海": {"temperature":"18℃", "weather": "多云转晴", "wind": "小风"},
    }
    return city_ob.get(city,f"城市不存在,{city}无数据")
def read_file_txt(file_path:str):
    """读取本地txt文件"""
    try:
        if not file_path.lower().endswith(".txt"):
            return "文件格式错误，请输入txt文件"
        with open(file_path, "r", encoding="utf-8") as f:
            content=f.read()
        if len(content)>2000:
            content=content[:2000]+"\n...(内容过长，已截断前2000字)"
        return content
    except Exception as e:
        return f"读取文件出错:{e}"
    except FileNotFoundError:
        return "文件未找到，请检查文件路径"

tools_chemra=[{
    "type":"function",
    "function":{
        "name":"get_weather",
        "description":"获取相应城市的温度情况",
        "parameters":{
            "type":"object",
            "properties":{
                "city":{
                    "type":"string",
                    "description":"城市名称"
                }
            },
            "required":["city"]
        }
    }
},{
    "type":"function",
    "function":{
        "name":"read_file_txt",
        "description":"读取本地txt文件",
        "parameters":{
            "type":"object",
            "properties":{
                "file_path":{
                    "type":"string",
                    "description":"文件路径"
                }
            },
            "required":["file_path"]
        }
    }
}]
