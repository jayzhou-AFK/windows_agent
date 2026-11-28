import streamlit as st
from memory.memory_book import MemoryBook
from gongsi.Executor import Executor
from gongsi.Plan import Planner

st.set_page_config(page_title="小智Agent", page_icon="🧠", layout="wide")
st.title("🧠 小智Agent (有记忆 / 会分工 / 能看到思考过程)")

# ---------------- 侧边栏 ----------------
with st.sidebar:
    st.header("🔍 内部思考 (实时)")
    if "logs" not in st.session_state:
        st.session_state.logs = []

    # 用一个占位符来实时更新侧边栏，而不是全部重写
    log_placeholder = st.empty()


    def log(text):
        st.session_state.logs.append(text)
        # 把列表拼成字符串，实时刷新在侧边栏
        log_placeholder.markdown("\n\n".join(st.session_state.logs))


    if st.button("🗑️ 清空记忆和日志"):
        st.session_state.nb.history = []
        st.session_state.nb.summary = ""
        st.session_state.nb.save()
        st.session_state.logs = []
        st.rerun()

# ---------------- 记忆初始化 ----------------
if "nb" not in st.session_state:
    st.session_state.nb = MemoryBook("你是小智，一个乐于助人的助手，能查天气、读文件。", max_turns=10)
nb = st.session_state.nb

# 画历史记录
for m in nb.get_memory_info():
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# ---------------- 输入与处理 ----------------
if prompt := st.chat_input("比如：北京天气怎么样，看看 D:/备忘.txt"):
    nb.add("user", prompt)
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # 1. 规划阶段
        with st.status("秘书正在规划...", expanded=True) as status:
            log("🧭 秘书开始拆解任务")
            p = Planner(prompt)

            if p.get("error"):
                log(f"⚠️ 规划出问题：{p['error']}")
                st.warning("规划出了点问题，我降级直接回答。")
            else:
                for i, s in enumerate(p.get("steps", [])):
                    log(f"  - 步骤{i + 1}: {s}")
            status.update(label="秘书规划完成", state="complete")

        # 2. 执行阶段
        with st.status("员工正在执行...", expanded=True) as status:
            # 确保即使规划报错，也传空列表给执行器
            r = Executor(prompt, p.get("steps", []))
            # 更新侧边栏日志
            for l in r.get("logs", []):
                log("  🔧 " + l)
            if r.get("error"):
                log(f"⚠️ 执行出错：{r['error']}")
            status.update(label="员工执行完成", state="complete")

            # 取出最终的答案
            ans = r.get("answer", "抱歉，我出了一点状况。")

        # 3. 显示最终回答
        st.markdown(ans)

    # 存入记忆
    nb.add("assistant", ans)

