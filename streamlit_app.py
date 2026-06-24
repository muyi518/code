import streamlit as st
import pandas as pd
import numpy as np

# 页面基础配置
st.set_page_config(page_title="房贷计算器", layout="wide")
st.title("🏠 房贷计算器")
st.caption("支持等额本息与等额本金对比，自动生成还款计划表--潇洒🐑")

# --- 侧边栏：输入参数 ---
st.sidebar.header("贷款参数设置")
total_price = st.sidebar.number_input("房屋总价 (万元)", min_value=0.0, value=100.0, step=10.0)
down_payment_rate = st.sidebar.slider("首付比例 (%)", min_value=0, max_value=90, value=0, step=5)
loan_years = st.sidebar.slider("贷款年限 (年)", min_value=1, max_value=30, value=10)
annual_rate = st.sidebar.number_input("年利率 (%)", min_value=0.0, value=2.6, step=0.05) / 100

# 新增：还款方式选择
repayment_method = st.sidebar.radio(
    "选择还款方式",
    ["等额本息", "等额本金"],
    index=0
)

# 计算贷款总额
loan_amount = total_price * (1 - down_payment_rate / 100) * 10000  # 转换为元
total_months = loan_years * 12
monthly_rate = annual_rate / 12

# --- 核心计算逻辑 ---
# 1. 等额本息计算 (Equal Principal and Interest)
if monthly_rate == 0:
    monthly_payment_ei = loan_amount / total_months
else:
    monthly_payment_ei = loan_amount * monthly_rate * (1 + monthly_rate)**total_months / ((1 + monthly_rate)**total_months - 1)
total_interest_ei = monthly_payment_ei * total_months - loan_amount

# 2. 等额本金计算 (Equal Principal)
monthly_principal = loan_amount / total_months
first_month_ep = monthly_principal + loan_amount * monthly_rate
last_month_ep = monthly_principal + monthly_principal * monthly_rate
total_interest_ep = (total_months + 1) * loan_amount * monthly_rate / 2

# --- 页面展示区 ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 核心指标对比")
    metrics_data = {
        "还款方式": ["等额本息", "等额本金"],
        "首月还款 (元)": [f"{monthly_payment_ei:,.2f}", f"{first_month_ep:,.2f}"],
        "末月还款 (元)": [f"{monthly_payment_ei:,.2f}", f"{last_month_ep:,.2f}"],
        "总利息 (元)": [f"{total_interest_ei:,.2f}", f"{total_interest_ep:,.2f}"],
        "总还款额 (元)": [f"{monthly_payment_ei * total_months:,.2f}", f"{loan_amount + total_interest_ep:,.2f}"]
    }
    st.dataframe(pd.DataFrame(metrics_data).set_index("还款方式"), width='stretch')

with col2:
    st.subheader("📈 还款趋势图")
    months = np.arange(1, total_months + 1)
    
    # 根据选择的还款方式展示不同的图表
    if repayment_method == "等额本息":
        ei_monthly_principal = monthly_payment_ei * ((1 + monthly_rate) ** (months - 1)) / ((1 + monthly_rate) ** total_months)
        ei_monthly_interest = monthly_payment_ei - ei_monthly_principal
        chart_data = pd.DataFrame({
            "月份": months,
            "本金": ei_monthly_principal,
            "利息": ei_monthly_interest
        }).set_index("月份")
    else:  # 等额本金
        ep_monthly_interest = monthly_principal * monthly_rate * (total_months - months + 1)
        chart_data = pd.DataFrame({
            "月份": months,
            "本金": np.full(total_months, monthly_principal),
            "利息": ep_monthly_interest
        }).set_index("月份")
        
    st.area_chart(chart_data)

# --- 底部：详细还款计划表 ---
st.divider()
# 动态显示当前选择的还款方式
st.subheader(f"📋 详细还款计划表 ({repayment_method})")

schedule_data = []
remaining = loan_amount

if repayment_method == "等额本息":
    for m in range(1, total_months + 1):
        interest = remaining * monthly_rate
        principal = monthly_payment_ei - interest
        remaining -= principal
        schedule_data.append({
            "期数": m,
            "月供 (元)": round(monthly_payment_ei, 2),
            "本金 (元)": round(principal, 2),
            "利息 (元)": round(interest, 2),
            "剩余本金 (元)": round(max(remaining, 0), 2)
        })
else:  # 等额本金
    for m in range(1, total_months + 1):
        interest = remaining * monthly_rate
        remaining -= monthly_principal
        schedule_data.append({
            "期数": m,
            "月供 (元)": round(monthly_principal + interest, 2),
            "本金 (元)": round(monthly_principal, 2),
            "利息 (元)": round(interest, 2),
            "剩余本金 (元)": round(max(remaining, 0), 2)
        })

schedule_df = pd.DataFrame(schedule_data)
st.dataframe(schedule_df, width='stretch', height=400)

# 提供CSV下载功能
csv = schedule_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 下载还款计划表 (CSV)",
    data=csv,
    file_name=f"{repayment_method}_房贷还款计划表.csv",
    mime="text/csv"
)
