import json
import os
from openai import OpenAI
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"),base_url="https://api.deepseek.com")
class MemoryBook:
    def __init__(self,system_prompt:str,max_turns:int=10,file_path:str="memory.json"):
        self.system=system_prompt
        self.max_turns=max_turns
        self.file_path=file_path
        self.load()
        #加一条老记忆摘要
        self.summary=""
        self.memory=[]
    #添加历史记忆
    def add(self,role:str,content:str):
        self.memory.append({"role":role,"content":content})
        if len(self.memory)>self.max_turns*2:
            self.set_summary()
        self.save()
    #设定旧记忆的设置
    def set_summary(self):
        """将最老的一条的user+assistant的对话作为摘要,并从历史里摘除"""
        if len(self.memory)<2:
            return
        old_memory=self.memory[:2]
        text="\n".join(f"{item['role']}: {item['content']}" for item in old_memory)
        #调用模型生成摘要
        res=client.chat.completions.create(
            model="deepseek-v4-pro",
            messages=[{"role":"system","content":"把下面这段对话压成不超过50字，保留关键事实（人名、偏好、结论）"},
                      {"role":"user","content":text}],
        )
        new_sum=res.choices[0].message.content
        self.summary=(self.summary+new_sum).strip()[:1500]
        self.memory=self.memory[2:]
    #取历史记录信息
    def get_memory_info(self):
        # 构建 system 提示词
        system_content = self.system
        if self.summary:
            system_content += f"\n\n历史摘要: {self.summary}"
        # 用列表存放标准的 messages 格式
        messages = [{"role": "system", "content": system_content}]
        # 取出最近的对话，直接 extend 进列表
        recent = self.memory[-2 * self.max_turns:]
        messages.extend(recent)
        # 直接返回列表
        return messages
    #保存信息
    def save(self):
        with open(self.file_path,"w",encoding="utf-8")as f:
            json.dump(self.memory,f,ensure_ascii=False,indent=2)
    #加载信息
    def load(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path,"r",encoding="utf-8")as f:
                    self.memory=json.load(f)
            except Exception as e:
                print(f"Error loading memory from {self.file_path}: {e}")
                self.memory=[]
    #清理信息
    def clear(self):
        self.memory=[]
        self.save()

