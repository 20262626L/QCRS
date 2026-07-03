import streamlit as st
import pandas as pd
from lottery_engine import LotterySystem

st.set_page_config(page_title="闭环规则分析", layout="wide")
st.title("四组数字闭环分析系统")

if "sys" not in st.session_state:
    st.session_state.sys = LotterySystem()
if "rows" not in st.session_state:
    st.session_state.rows = []

sys = st.session_state.sys
rows = st.session_state.rows

with st.sidebar:
    st.header("输入开奖")
    raw = st.text_area("每期10个数字（1-10），空格或逗号分隔，每行一期",
                       height=250,
                       placeholder="例：\n2 4 1 3 6 7 8 9 10 5\n1 6 7 5 4 2 8 10 3 9")
    if st.button("解析并喂入"):
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        ok = 0
        for l in lines:
            parts = l.replace(",", " ").split()
            if len(parts) != 10:
                st.warning(f"跳过：{l}（不是10个数）")
                continue
            try:
                nums = [int(x) for x in parts]
                assert all(1 <= n <= 10 for n in nums)
            except:
                st.warning(f"跳过：{l}（数字需1-10）")
                continue
            entry = sys.feed(nums)
            rows.append(entry)
            ok += 1
        st.success(f"喂入{ok}期，当前共{len(rows)}期")

    if st.button("重置系统"):
        st.session_state.sys = LotterySystem()
        st.session_state.rows = []
        st.rerun()

c1, c2 = st.columns([2, 1])

with c1:
    st.subheader("期数记录")
    if rows:
        df = pd.DataFrame([{
            "期数": r["period"],
            "开奖": " ".join(map(str, r["numbers"])),
            "状态": r["msg"],
            "建议": r.get("suggestion", "")
        } for r in rows])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.caption("暂无数据，请在左侧输入")

with c2:
    st.subheader("当前状态")
    if sys.state == 'OBSERVE_FIRST':
        st.info("等待观察第一期（出1）")
    elif sys.state == 'OBSERVE_SECOND':
        st.info("观察第二期（出1）中…")
    elif sys.state == 'WAIT_TRIGGER':
        st.warning("观察完成，等第三期出1触发")
    elif sys.state in ('BETTING', 'ADD_BETTING'):
        rnd = "主线" if sys.state == 'BETTING' else ("新增第一轮" if sys.add_round == 1 else "新增第二轮")
        st.success(f"{rnd}进行中")
        st.write(f"下注列：**第{sys.bet_col+1}列**")
        st.write(f"下注组：**{GROUP_NAMES[sys.bet_group]}**")
        st.write(f"剩余期数：**{sys.bet_round_left}**")
    else:
        st.caption("闲置")

st.divider()
cols = st.columns(11)
nums = []
for i in range(10):
    with cols[i]:
        v = st.number_input(f"列{i+1}", 1, 10, 1, key=f"col_{i}_{len(rows)}")
        nums.append(int(v))
with cols[10]:
    st.write("")
    st.write("")
    if st.button("追加一期"):
        entry = sys.feed(nums)
        rows.append(entry)
        st.rerun()