from Plan  import Planner
from Executor import Executor

p=Planner("北京天气怎么样")
print(f"秘书规划：{p}")
r=Executor("北京天气怎么样",p.get("steps",[]))
print("答案：", r["answer"])
print("日志: ", r.get("error"))
for l in r["logs"]:
    print("  -", l)

