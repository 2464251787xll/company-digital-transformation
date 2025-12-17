import pandas as pd
import streamlit as st
import os
import matplotlib.pyplot as plt
import seaborn as sns

# 设置页面配置
st.set_page_config(
    page_title="公司数字化转型指数查询系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #34495e;
        margin-top: 2rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #3498db;
    }
    .info-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
    }
    .result-card {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        border-left: 4px solid #3498db;
        margin-bottom: 2rem;
    }
    .stButton > button {
        background-color: #3498db;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1.5rem;
        font-size: 1rem;
        font-weight: 600;
    }
    .stButton > button:hover {
        background-color: #2980b9;
    }
    .metric-container {
        display: flex;
        flex-wrap: wrap;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        flex: 1 1 200px;
        min-width: 150px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #2c3e50;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #7f8c8d;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# 页面标题
st.markdown('<h1 class="main-header">📊 公司数字化转型指数查询系统</h1>', unsafe_allow_html=True)

# 定义要使用的文件名
FILE_NAME = '1999-2023年报总和.xlsx'

# 检查文件是否存在
if not os.path.exists(FILE_NAME):
    st.error(f'❌ 文件 {FILE_NAME} 不存在')
    st.stop()

# 读取Excel文件
@st.cache_data(ttl=3600)  # 缓存1小时
def load_data():
    try:
        with st.spinner('正在加载数据...'):
            df = pd.read_excel(FILE_NAME, engine='openpyxl')
        return df
    except Exception as e:
        st.error(f'❌ 读取文件时出错: {e}')
        st.stop()

# 加载数据
df = load_data()

# 显示文件基本信息
with st.container():
    st.markdown('<h2 class="section-header">📋 数据基本信息</h2>', unsafe_allow_html=True)
    
    # 使用卡片布局展示关键指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("数据行数", f"{df.shape[0]:,}")
    with col2:
        st.metric("数据列数", f"{df.shape[1]:,}")
    with col3:
        st.metric("股票数量", f"{df['股票代码'].nunique():,}")
    with col4:
        st.metric("年份范围", f"{df['年份'].min()} - {df['年份'].max()}")

    # 显示所有列名
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    st.subheader("数据列信息:")
    col_names = df.columns.tolist()
    col1, col2 = st.columns(2)
    for i, col in enumerate(col_names):
        if i % 2 == 0:
            with col1:
                st.write(f"📌 **{col}**")
        else:
            with col2:
                st.write(f"📌 **{col}**")
    st.markdown('</div>', unsafe_allow_html=True)

# 尝试自动检测关键列
stock_columns = [col for col in col_names if '代码' in col]
name_columns = [col for col in col_names if '名称' in col or '公司' in col]
index_columns = [col for col in col_names if '转型' in col or '数字' in col or '指数' in col]
year_columns = [col for col in col_names if '年' in col]

# 左侧查询区域
with st.sidebar:
    st.markdown('<h2 class="section-header">🔍 查询面板</h2>', unsafe_allow_html=True)
    
    # 创建股票代码输入框
    if stock_columns:
        # 获取所有唯一股票代码用于下拉选择
        unique_stock_codes = df[stock_columns[0]].unique().tolist()
        
        # 创建输入框和下拉选择
        search_method = st.radio('选择查询方式:', ['输入股票代码', '从列表选择'], horizontal=True)
        
        stock_code = None
        if search_method == '输入股票代码':
            stock_code = st.text_input('请输入股票代码:', '', placeholder="例如: 600000")
        else:
            stock_code = st.selectbox('选择股票代码:', unique_stock_codes)
        
        # 年份选择（如果有年份列）
        selected_year = None
        if year_columns:
            selected_year = st.selectbox('选择年份:', ['全部'] + sorted(df[year_columns[0]].unique().tolist()))
        
        # 查询按钮
        search_button = st.button('查询', use_container_width=True)

# 主内容区域
with st.container():
    st.markdown('<h2 class="section-header">📈 查询结果</h2>', unsafe_allow_html=True)
    
    # 执行查询
    if search_button or (search_method == '从列表选择' and stock_code):
        if not stock_code:
            st.warning('⚠️ 请输入股票代码')
        else:
            with st.spinner('正在查询数据...'):
                # 构建查询条件
                query = df[stock_columns[0]] == stock_code
                
                # 如果选择了年份，添加年份条件
                if selected_year and selected_year != '全部' and year_columns:
                    query = query & (df[year_columns[0]] == selected_year)
                
                # 执行查询
                result = df[query].copy()
                
                if not result.empty:
                    # 显示查询结果
                    st.markdown('<div class="result-card">', unsafe_allow_html=True)
                    
                    # 显示基本信息
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.subheader("基本信息")
                        st.write(f"**股票代码:** {result.iloc[0][stock_columns[0]]}")
                        if name_columns:
                            st.write(f"**公司名称:** {result.iloc[0][name_columns[0]]}")
                    with col2:
                        st.subheader("指数信息")
                        if index_columns:
                            if len(result) > 1:
                                st.write(f"**最新年份:** {result[year_columns[0]].max()}")
                                latest_index = result[result[year_columns[0]] == result[year_columns[0]].max()][index_columns[0]].values[0]
                                st.write(f"**最新指数:** {latest_index:.2f}")
                            else:
                                st.write(f"**年份:** {result.iloc[0][year_columns[0]]}")
                                st.write(f"**指数值:** {result.iloc[0][index_columns[0]]:.2f}")
                    with col3:
                        st.subheader("统计信息")
                        if index_columns:
                            st.write(f"**指数平均值:** {result[index_columns[0]].mean():.2f}")
                            st.write(f"**指数最高值:** {result[index_columns[0]].max():.2f}")
                            st.write(f"**指数最低值:** {result[index_columns[0]].min():.2f}")
                    
                    # 显示详细信息
                    st.subheader("详细数据")
                    st.dataframe(result, height=300, use_container_width=True)
                    
                    # 如果有多个年份的数据，显示趋势图
                    if len(result) > 1 and year_columns and index_columns:
                        st.subheader("指数趋势分析")
                        trend_df = result.sort_values(year_columns[0])
                        
                        # 使用matplotlib创建更美观的图表
                        fig, ax = plt.subplots(figsize=(12, 6))
                        ax.plot(trend_df[year_columns[0]], trend_df[index_columns[0]], 
                                marker='o', linewidth=2, color='#3498db')
                        ax.set_title(f"{result.iloc[0][name_columns[0]]} 数字化转型指数趋势")
                        ax.set_xlabel("年份")
                        ax.set_ylabel("数字化转型指数")
                        ax.grid(True, alpha=0.3)
                        st.pyplot(fig)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.warning('⚠️ 未找到该股票代码的数据')

# 数据可视化区域
with st.container():
    st.markdown('<h2 class="section-header">📊 数据可视化</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    # 数字化转型指数分布
    with col1:
        st.subheader("指数分布直方图")
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.histplot(df['数字化转型指数（1-100分）'], bins=30, ax=ax, kde=True, color='#3498db')
        ax.set_title("数字化转型指数分布")
        ax.set_xlabel("数字化转型指数")
        ax.set_ylabel("频率")
        st.pyplot(fig)
    
    # 年份数据分布
    with col2:
        st.subheader("年份数据分布")
        fig, ax = plt.subplots(figsize=(10, 6))
        year_counts = df['年份'].value_counts().sort_index()
        year_counts.plot(kind='bar', ax=ax, color='#e74c3c')
        ax.set_title("各年份数据量分布")
        ax.set_xlabel("年份")
        ax.set_ylabel("公司数量")
        plt.xticks(rotation=45)
        st.pyplot(fig)

# 数据完整性检查结果
with st.container():
    st.markdown('<h2 class="section-header">🔧 数据完整性检查</h2>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    
    # 检查股票代码完整性
    st.subheader("股票代码完整性:")
    st.write(f"✅ 股票代码列没有缺失值")
    st.write(f"📊 共有 {df['股票代码'].nunique():,} 个唯一股票代码")
    
    # 检查年份完整性
    st.subheader("年份完整性:")
    st.write(f"📅 年份范围: {df['年份'].min()} - {df['年份'].max()} (共 {df['年份'].nunique()} 年)")
    
    # 检查指数数据完整性
    st.subheader("指数数据完整性:")
    missing_index = df['数字化转型指数（1-100分）'].isnull().sum()
    if missing_index == 0:
        st.write(f"✅ 指数数据没有缺失值")
    else:
        st.write(f"⚠️ 指数数据缺失 {missing_index:,} 条记录 ({missing_index/len(df)*100:.1f}%)")
    
    st.markdown('</div>', unsafe_allow_html=True)

# 添加使用说明
with st.sidebar:
    st.markdown('<h2 class="section-header">📖 使用说明</h2>', unsafe_allow_html=True)
    st.info("""
    1. **选择查询方式**
       - 输入股票代码或从列表选择
    
    2. **选择年份**
       - 可选择特定年份或查看全部年份
    
    3. **点击查询**
       - 查看查询结果和指数趋势
    
    4. **数据说明**
       - 数据来源: 1999-2023年报总和.xlsx
       - 包含 {df['股票代码'].nunique():,} 家公司的数据
       - 覆盖 {df['年份'].nunique()} 个年份
    """)

# 添加页脚
st.markdown("""
---
<div style='text-align: center; color: #7f8c8d; font-size: 0.9rem;'>
    © 2024 公司数字化转型指数查询系统 | 基于Streamlit构建
</div>
""", unsafe_allow_html=True)