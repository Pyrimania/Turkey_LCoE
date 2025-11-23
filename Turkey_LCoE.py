import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager
import base64
import io
from datetime import datetime


# 设置matplotlib字体
def setup_matplotlib_font(language):
    """根据语言设置matplotlib字体"""
    if language == "中文":
        # 尝试设置中文字体
        try:
            # 查找系统中可用的中文字体
            chinese_fonts = ['SimHei', 'Microsoft YaHei', 'SimSun', 'DejaVu Sans']
            available_fonts = [f.name for f in font_manager.fontManager.ttflist]

            for font in chinese_fonts:
                if font in available_fonts:
                    plt.rcParams['font.family'] = font
                    plt.rcParams['font.sans-serif'] = [font]
                    break
            else:
                # 如果没有找到中文字体，使用默认字体
                plt.rcParams['font.family'] = 'DejaVu Sans'
        except:
            plt.rcParams['font.family'] = 'DejaVu Sans'
    else:
        plt.rcParams['font.family'] = 'DejaVu Sans'
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans']


def get_table_download_link(df, filename, text):
    """生成表格下载链接"""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-align: center; text-decoration: none; display: inline-block; border-radius: 4px;">{text}</a>'
    return href


def get_image_download_link(fig, filename, text):
    """生成图片下载链接"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=300, bbox_inches='tight')
    buf.seek(0)
    image_b64 = base64.b64encode(buf.getvalue()).decode()
    href = f'<a href="data:image/png;base64,{image_b64}" download="{filename}" style="background-color: #2196F3; color: white; padding: 10px 20px; text-align: center; text-decoration: none; display: inline-block; border-radius: 4px;">{text}</a>'
    return href


def get_excel_download_link(data_dict, filename, text):
    """生成Excel下载链接"""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for sheet_name, data in data_dict.items():
            if isinstance(data, pd.DataFrame):
                data.to_excel(writer, sheet_name=sheet_name, index=False)

    excel_data = output.getvalue()
    b64 = base64.b64encode(excel_data).decode()
    href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="{filename}" style="background-color: #FF9800; color: white; padding: 10px 20px; text-align: center; text-decoration: none; display: inline-block; border-radius: 4px;">{text}</a>'
    return href

# 初始化session state
if 'language' not in st.session_state:
    st.session_state.language = "English"

# 添加标准计算模式的参数存储
if 'standard_params' not in st.session_state:
    st.session_state.standard_params = {
        'total_lifetime': 30,
        'construction_years': 1,
        'discount_rate': 10.0,
        'total_investment': 1000000000.0,
        'annual_opex': 40000000.0,
        'annual_energy': 2000000.0,
        'lcoe_result': None,
        'detailed_data': None,
        'total_cost_pv': None,
        'total_energy_pv': None
    }

# 添加敏感性分析模式的参数存储
if 'sensitivity_params' not in st.session_state:
    st.session_state.sensitivity_params = {
        'base_investment': 1000000000.0,
        'investment_range': 20,
        'base_opex': 40000000.0,
        'opex_range': 20,
        'base_energy': 2000000.0,
        'energy_range': 20,
        'total_lifetime': 30,
        'discount_rate': 10.0,
        'sensitivity_results': None
    }

# 添加多方案比较模式的参数存储
if 'multiscenario_params' not in st.session_state:
    st.session_state.multiscenario_params = {
        'num_scenarios': 3,
        'scenarios': [],
        'construction_years': 1,
        'discount_rate': 10.0,
        'comparison_results': None
    }

# 设置页面
st.set_page_config(
    page_title="LCoE Calculator / LCoE计算器",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 文本字典
text_dict = {
    "English": {
        "title": "⚡ LCoE Calculator",
        "navigation": "Navigation",
        "modes": ["Standard Calculation", "Sensitivity Analysis", "Multi-Scenario Comparison", "About LCoE"],
        "standard_title": "Standard LCoE Calculation",
        "project_params": "Project Parameters",
        "total_lifetime": "Total Project Lifetime (years)",
        "construction_years": "Construction Period (years)",
        "discount_rate": "Discount Rate (%)",
        "economic_params": "Economic Parameters",
        "total_investment": "Total Investment Cost (currency)",
        "annual_opex": "Annual O&M Cost (currency/year)",
        "annual_energy": "Annual Energy Production (MWh/year)",
        "calculate_button": "Calculate LCoE",
        "results": "Calculation Results",
        "detailed_data": "Detailed Data Table",
        "cost_analysis": "Cost Composition Analysis",
        "sensitivity_title": "Sensitivity Analysis",
        "base_params": "Base Parameters",
        "base_investment": "Base Investment Cost",
        "investment_range": "Investment Cost Variation Range (±%)",
        "base_opex": "Base O&M Cost",
        "opex_range": "O&M Cost Variation Range (±%)",
        "base_energy": "Base Energy Production",
        "energy_range": "Energy Production Variation Range (±%)",
        "fixed_params": "Fixed Parameters",
        "project_lifetime": "Project Lifetime",
        "run_sensitivity": "Run Sensitivity Analysis",
        "sensitivity_results": "Sensitivity Analysis Results",
        "sensitivity_chart": "Sensitivity Analysis Chart",
        "multi_scenario_title": "Multi-Scenario LCoE Comparison",
        "multi_scenario_info": "In this mode, you can input multiple project scenarios and compare their economic performance",
        "num_scenarios": "Number of Scenarios",
        "scenario_name": "Scenario Name",
        "common_params": "Common Parameters",
        "compare_button": "Compare Scenarios",
        "comparison_results": "Scenario Comparison Results",
        "comparison_charts": "Scenario Comparison Charts",
        "about_title": "About Levelized Cost of Energy (LCoE)",
        "export_section": "Export Results",
        "download_data": "Download Data (CSV)",
        "download_chart": "Download Chart (PNG)",
        "download_all": "Download All Results (Excel)",
        "export_success": "Export completed successfully!",
        "export_error": "Please enter a valid file path",
        "export_note": "The file will be saved with all data and charts",
        "investment_label": "Investment Cost PV",
        "opex_label": "O&M Cost PV",
        "language_button": "切换到中文"
    },
    "中文": {
        "title": "⚡ LCoE平准化度电成本计算器",
        "navigation": "导航",
        "modes": ["标准计算", "敏感性分析", "多方案比较", "关于LCoE"],
        "standard_title": "标准LCoE计算",
        "project_params": "项目参数",
        "total_lifetime": "项目总生命周期（年）",
        "construction_years": "建设期年数",
        "discount_rate": "折现率（%）",
        "economic_params": "经济参数",
        "total_investment": "总投资成本（货币单位）",
        "annual_opex": "年运营维护成本（货币单位/年）",
        "annual_energy": "年发电量（MWh/年）",
        "calculate_button": "计算LCoE",
        "results": "计算结果",
        "detailed_data": "详细数据表",
        "cost_analysis": "成本构成分析",
        "sensitivity_title": "敏感性分析",
        "base_params": "基础参数",
        "base_investment": "基础投资成本",
        "investment_range": "投资成本变化范围（±%）",
        "base_opex": "基础运营成本",
        "opex_range": "运营成本变化范围（±%）",
        "base_energy": "基础发电量",
        "energy_range": "发电量变化范围（±%）",
        "fixed_params": "固定参数",
        "project_lifetime": "项目生命周期",
        "run_sensitivity": "进行敏感性分析",
        "sensitivity_results": "敏感性分析结果",
        "sensitivity_chart": "敏感性分析图表",
        "multi_scenario_title": "多方案LCoE比较",
        "multi_scenario_info": "在此模式下，您可以输入多个不同的项目方案并进行比较分析",
        "num_scenarios": "方案数量",
        "scenario_name": "方案名称",
        "common_params": "公共参数",
        "compare_button": "比较方案",
        "comparison_results": "方案比较结果",
        "comparison_charts": "方案比较图表",
        "about_title": "关于平准化度电成本(LCoE)",
        "export_section": "导出结果",
        "download_data": "下载数据 (CSV)",
        "download_chart": "下载图表 (PNG)",
        "download_all": "下载全部结果 (Excel)",
        "export_success": "导出成功完成！",
        "export_error": "请输入有效的文件路径",
        "export_note": "文件将包含所有数据和图表",
        "investment_label": "投资成本现值",
        "opex_label": "运营成本现值",
        "language_button": "Switch to English"
    }
}

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-box {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .sensitivity-chart {
        background-color: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .download-button {
    background-color: #4CAF50;
    border: none;
    color: white;
    padding: 10px 20px;
    text-align: center;
    text-decoration: none;
    display: inline-block;
    font-size: 16px;
    margin: 4px 2px;
    cursor: pointer;
    border-radius: 4px;
}
    .download-button.csv { background-color: #4CAF50; }
    .download-button.png { background-color: #2196F3; }
    .download-button.excel { background-color: #FF9800; }
</style>
""", unsafe_allow_html=True)


def calculate_lcoe(total_investment, annual_opex, annual_energy,
                   total_lifetime, construction_years, discount_rate):
    """
    计算LCoE的核心函数
    """
    operation_years = total_lifetime - construction_years
    numerator = 0  # 分子：总成本现值
    denominator = 0  # 分母：总发电量现值

    # 建设期投资成本（均匀分配）
    annual_investment = total_investment / construction_years
    for t in range(construction_years):
        discount_factor = 1 / ((1 + discount_rate) ** (t + 1))
        numerator += annual_investment * discount_factor

    # 运营期
    for t in range(construction_years, total_lifetime):
        discount_factor = 1 / ((1 + discount_rate) ** (t + 1))
        numerator += annual_opex * discount_factor
        denominator += annual_energy * discount_factor

    return numerator / denominator if denominator != 0 else float('inf')


def calculate_present_values(total_investment, annual_opex, annual_energy,
                             total_lifetime, construction_years, discount_rate, language):
    """计算现值和详细数据"""
    annual_investment = total_investment / construction_years
    operation_years = total_lifetime - construction_years

    # 根据语言设置列名
    if language == "中文":
        year_col = '年份'
        phase_col = '阶段'
        investment_col = '投资成本'
        opex_col = '运维成本'
        energy_col = '发电量'
        discount_col = '折现因子'
        cost_pv_col = '成本现值'
        energy_pv_col = '发电量现值'
        construction_phase = '建设期'
        operation_phase = '运营期'
    else:
        year_col = 'Year'
        phase_col = 'Phase'
        investment_col = 'Investment Cost'
        opex_col = 'O&M Cost'
        energy_col = 'Energy Production'
        discount_col = 'Discount Factor'
        cost_pv_col = 'Cost PV'
        energy_pv_col = 'Energy PV'
        construction_phase = 'Construction'
        operation_phase = 'Operation'

    # 计算各年数据
    years_data = []

    # 建设期
    for t in range(construction_years):
        discount_factor = 1 / ((1 + discount_rate) ** (t + 1))
        year_data = {
            year_col: t + 1,
            phase_col: construction_phase,
            investment_col: annual_investment,
            opex_col: 0,
            energy_col: 0,
            discount_col: discount_factor,
            cost_pv_col: annual_investment * discount_factor,
            energy_pv_col: 0
        }
        years_data.append(year_data)

    # 运营期
    for t in range(construction_years, total_lifetime):
        discount_factor = 1 / ((1 + discount_rate) ** (t + 1))
        year_data = {
            year_col: t + 1,
            phase_col: operation_phase,
            investment_col: 0,
            opex_col: annual_opex,
            energy_col: annual_energy,
            discount_col: discount_factor,
            cost_pv_col: annual_opex * discount_factor,
            energy_pv_col: annual_energy * discount_factor
        }
        years_data.append(year_data)

    df = pd.DataFrame(years_data)

    # 计算总和
    total_cost_pv = df[cost_pv_col].sum()
    total_energy_pv = df[energy_pv_col].sum()

    return df, total_cost_pv, total_energy_pv


def main():
    # 语言切换按钮
    col1, col2, col3 = st.columns([3, 1, 1])
    with col3:
        if st.button(text_dict[st.session_state.language]["language_button"]):
            if st.session_state.language == "English":
                st.session_state.language = "中文"
            else:
                st.session_state.language = "English"
            st.rerun()

    # 设置matplotlib字体
    setup_matplotlib_font(st.session_state.language)

    # 获取当前语言文本
    t = text_dict[st.session_state.language]

    # 页面标题
    st.markdown(f'<h1 class="main-header">{t["title"]}</h1>', unsafe_allow_html=True)

    # 侧边栏 - 导航
    st.sidebar.title(t["navigation"])
    app_mode = st.sidebar.selectbox("", t["modes"])

    if app_mode == t["modes"][0]:
        standard_calculation(t)
    elif app_mode == t["modes"][1]:
        sensitivity_analysis(t)
    elif app_mode == t["modes"][2]:
        multi_scenario_comparison(t)
    else:
        about_lcoe(t)


def standard_calculation(t):
    """标准计算模式"""
    st.header(t["standard_title"])

    # 添加重置按钮
    col1, col2, col3 = st.columns([3, 1, 1])
    with col2:
        if st.button("🔁 重置参数" if st.session_state.language == "中文" else "🔁 Reset Parameters"):
            st.session_state.standard_params = {
                'total_lifetime': 30,
                'construction_years': 1,
                'discount_rate': 10.0,
                'total_investment': 1000000000.0,
                'annual_opex': 40000000.0,
                'annual_energy': 2000000.0,
                'lcoe_result': None,
                'detailed_data': None,
                'total_cost_pv': None,
                'total_energy_pv': None
            }
            st.rerun()

    # 恢复保存的参数
    params = st.session_state.standard_params

    # 修改输入控件，使用保存的参数值
    with col1:
        st.subheader(t["project_params"])
        total_lifetime = st.number_input(
            t["total_lifetime"],
            min_value=1,
            max_value=100,
            value=params['total_lifetime'],
            key="std_total_lifetime"
        )

        construction_years = st.number_input(
            t["construction_years"],
            min_value=1,
            max_value=10,
            value=params['construction_years'],
            key="std_construction_years"
        )

        discount_rate = st.slider(
            t["discount_rate"],
            min_value=1.0,
            max_value=20.0,
            value=params['discount_rate'],
            step=0.5,
            key="std_discount_rate"
        ) / 100

    with col2:
        st.subheader(t["economic_params"])
        total_investment = st.number_input(
            t["total_investment"],
            min_value=0.0,
            value=params['total_investment'],
            format="%.2f",
            key="std_total_investment"
        )

        annual_opex = st.number_input(
            t["annual_opex"],
            min_value=0.0,
            value=params['annual_opex'],
            format="%.2f",
            key="std_annual_opex"
        )

        annual_energy = st.number_input(
            t["annual_energy"],
            min_value=0.0,
            value=params['annual_energy'],
            format="%.2f",
            key="std_annual_energy"
        )

    # 添加货币单位定义
    if st.session_state.language == "中文":
        currency_unit = "CU"
    else:
        currency_unit = "CU"

    # 计算按钮
    if st.button(t["calculate_button"], type="primary", key="calculate_lcoe"):
        if construction_years >= total_lifetime:
            st.error(
                "错误：建设期必须小于总生命周期" if st.session_state.language == "中文" else "Error: Construction period must be less than total lifetime")
            return

        if annual_energy <= 0:
            st.error(
                "错误：年发电量必须大于0" if st.session_state.language == "中文" else "Error: Annual energy production must be greater than 0")
            return

        # 保存当前参数到session_state
        st.session_state.standard_params.update({
            'total_lifetime': total_lifetime,
            'construction_years': construction_years,
            'discount_rate': discount_rate * 100,  # 保存原始值
            'total_investment': total_investment,
            'annual_opex': annual_opex,
            'annual_energy': annual_energy
        })

        # 计算LCoE
        lcoe = calculate_lcoe(
            total_investment, annual_opex, annual_energy,
            total_lifetime, construction_years, discount_rate
        )

        # 计算现值
        df, total_cost_pv, total_energy_pv = calculate_present_values(
            total_investment, annual_opex, annual_energy,
            total_lifetime, construction_years, discount_rate, st.session_state.language
        )

        # 在计算完成后保存结果
        st.session_state.standard_params.update({
            'lcoe_result': lcoe,
            'detailed_data': df,
            'total_cost_pv': total_cost_pv,
            'total_energy_pv': total_energy_pv
        })

        # 显示保存的结果（如果存在）
        if params['lcoe_result'] is not None:
            st.markdown('<div class="result-box">', unsafe_allow_html=True)
            st.subheader("📊" + t["results"])

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(label="LCoE", value=f"{params['lcoe_result']:.2f} {currency_unit}/MWh")
            with col2:
                st.metric(label="总成本现值" if st.session_state.language == "中文" else "Total Cost PV",
                          value=f"{params['total_cost_pv']:,.0f} {currency_unit}")
            with col3:
                st.metric(label="总发电量现值" if st.session_state.language == "中文" else "Total Energy PV",
                          value=f"{params['total_energy_pv']:,.0f} MWh")
            st.markdown('</div>', unsafe_allow_html=True)

        # 显示详细数据
        st.subheader("📈" + t["detailed_data"])
        st.dataframe(params['detailed_data'])

        # 成本构成图表
        st.subheader("📊 " + t["cost_analysis"])

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        # 根据语言设置标签
        if st.session_state.language == "中文":
            construction_label = '建设期'
            operation_label = '运营期'
            cost_pv_label = '成本现值'
            investment_label = '投资成本现值'
            opex_label = '运营成本现值'
            year_label = '年份'
            cost_trend_label = '年度运营成本现值趋势'
            cost_ylabel = '成本现值 (千货币单位)'
        else:
            construction_label = 'Construction'
            operation_label = 'Operation'
            cost_pv_label = 'Cost PV'
            investment_label = 'Investment Cost PV'
            opex_label = 'O&M Cost PV'
            year_label = 'Year'
            cost_trend_label = 'Annual O&M Cost Present Value Trend'
            cost_ylabel = 'Cost Present Value (Thousand Currency)'

        # 成本类型饼图
        investment_pv = df[df[list(df.columns)[1]] == construction_label][list(df.columns)[6]].sum()
        opex_pv = df[df[list(df.columns)[1]] == operation_label][list(df.columns)[6]].sum()

        cost_labels = [investment_label, opex_label]
        cost_values = [investment_pv, opex_pv]

        ax1.pie(cost_values, labels=cost_labels, autopct='%1.1f%%', startangle=90)
        ax1.set_title('现值成本构成' if st.session_state.language == "中文" else 'Present Value Cost Composition')

        # 年度成本趋势
        operational_years = df[df[list(df.columns)[1]] == operation_label]
        ax2.plot(operational_years[list(df.columns)[0]], operational_years[list(df.columns)[6]] / 1000, marker='o')
        ax2.set_xlabel(year_label)
        ax2.set_ylabel(cost_ylabel)
        ax2.set_title(cost_trend_label)
        ax2.grid(True, alpha=0.3)

        st.pyplot(fig)

        # 下载功能区域
        st.markdown("---")
        st.subheader("💾 " + t["export_section"])

        # 创建三列布局用于下载按钮
        col1, col2, col3 = st.columns(3)

        with col1:
            # 下载数据表格
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_filename = f"lcoe_data_{timestamp}.csv"
            csv_text = t["download_data"]
            st.markdown(get_table_download_link(df, csv_filename, csv_text), unsafe_allow_html=True)

        with col2:
            # 下载图表
            png_filename = f"lcoe_charts_{timestamp}.png"
            png_text = t["download_chart"]
            st.markdown(get_image_download_link(fig, png_filename, png_text), unsafe_allow_html=True)

        with col3:
            # 下载完整Excel报告
            excel_data = {
                "项目摘要": pd.DataFrame({
                    "参数": ["LCoE", "总成本现值", "总发电量现值", "项目生命周期", "建设期", "折现率"],
                    "数值": [f"{lcoe:.2f} {currency_unit}",
                             f"{total_cost_pv:,.0f} {currency_unit}",
                             f"{total_energy_pv:,.0f} MWh",
                             f"{total_lifetime} 年",
                             f"{construction_years} 年",
                             f"{discount_rate * 100}%"]
                }),
                "详细数据": df,
                "成本构成": pd.DataFrame({
                    "成本类型": [t["investment_label"], t["opex_label"]],
                    "现值": [investment_pv, opex_pv]
                })
            }

            excel_filename = f"lcoe_report_{timestamp}.xlsx"
            excel_text = t["download_all"]
            st.markdown(get_excel_download_link(excel_data, excel_filename, excel_text), unsafe_allow_html=True)

        st.markdown(f"*{t['export_note']}*")


def sensitivity_analysis(t):
    """敏感性分析模式"""
    st.header(t["sensitivity_title"])

    # 添加重置按钮
    col1, col2, col3 = st.columns([3, 1, 1])
    with col2:
        if st.button("🔁 重置参数" if st.session_state.language == "中文" else "🔁 Reset Parameters",
                     key="reset_sens_params"):
            st.session_state.sensitivity_params = {
                'base_investment': 1000000000.0,
                'investment_range': 20,
                'base_opex': 40000000.0,
                'opex_range': 20,
                'base_energy': 2000000.0,
                'energy_range': 20,
                'total_lifetime': 30,
                'discount_rate': 10.0,
                'sensitivity_results': None
            }
            st.rerun()

    # 恢复保存的参数
    params = st.session_state.sensitivity_params

    # 基础参数输入
    st.subheader(t["base_params"])
    col1, col2, col3 = st.columns(3)

    with col1:
        base_investment = st.number_input(
            t["base_investment"],
            min_value=0.0,
            value=params['base_investment'],
            key="sens_inv"
        )
        investment_range = st.slider(
            t["investment_range"],
            min_value=5,
            max_value=50,
            value=params['investment_range'],
            key="sens_inv_range"
        )

    with col2:
        base_opex = st.number_input(
            t["base_opex"],
            min_value=0.0,
            value=params['base_opex'],
            key="sens_opex"
        )
        opex_range = st.slider(
            t["opex_range"],
            min_value=5,
            max_value=50,
            value=params['opex_range'],
            key="sens_opex_range"
        )

    with col3:
        base_energy = st.number_input(
            t["base_energy"],
            min_value=0.0,
            value=params['base_energy'],
            key="sens_energy"
        )
        energy_range = st.slider(
            t["energy_range"],
            min_value=5,
            max_value=50,
            value=params['energy_range'],
            key="sens_energy_range"
        )

    # 固定参数
    st.subheader(t["fixed_params"])
    col1, col2 = st.columns(2)

    with col1:
        total_lifetime = st.number_input(
            t["project_lifetime"],
            min_value=1,
            value=params['total_lifetime'],
            key="sens_lifetime"
        )

    with col2:
        discount_rate = st.slider(
            t["discount_rate"],
            min_value=1.0,
            max_value=20.0,
            value=params['discount_rate'],
            key="sens_discount"
        ) / 100

    construction_years = 1  # 简化假设

    if st.button(t["run_sensitivity"], type="primary", key="run_sensitivity_analysis"):
        # 保存当前参数到session_state
        st.session_state.sensitivity_params.update({
            'base_investment': base_investment,
            'investment_range': investment_range,
            'base_opex': base_opex,
            'opex_range': opex_range,
            'base_energy': base_energy,
            'energy_range': energy_range,
            'total_lifetime': total_lifetime,
            'discount_rate': discount_rate * 100  # 保存原始值
        })

        # 生成敏感性分析场景
        scenarios = []

        # 投资成本变化
        for change in [-investment_range, 0, investment_range]:
            scenarios.append({
                'Parameter': 'Investment Cost' if st.session_state.language == "English" else '投资成本',
                'Variation': f"{change:+}%",
                'Investment Cost': base_investment * (1 + change / 100),
                'O&M Cost': base_opex,
                'Energy Production': base_energy
            })

        # 运营成本变化
        for change in [-opex_range, 0, opex_range]:
            if change == 0: continue  # 避免重复基础场景
            scenarios.append({
                'Parameter': 'O&M Cost' if st.session_state.language == "English" else '运营成本',
                'Variation': f"{change:+}%",
                'Investment Cost': base_investment,
                'O&M Cost': base_opex * (1 + change / 100),
                'Energy Production': base_energy
            })

        # 发电量变化
        for change in [-energy_range, 0, energy_range]:
            if change == 0: continue  # 避免重复基础场景
            scenarios.append({
                'Parameter': 'Energy Production' if st.session_state.language == "English" else '发电量',
                'Variation': f"{change:+}%",
                'Investment Cost': base_investment,
                'O&M Cost': base_opex,
                'Energy Production': base_energy * (1 + change / 100)
            })

        # 计算各场景LCoE
        results = []
        base_lcoe = calculate_lcoe(
            base_investment, base_opex, base_energy,
            total_lifetime, construction_years, discount_rate
        )

        for scenario in scenarios:
            lcoe = calculate_lcoe(
                scenario['Investment Cost'], scenario['O&M Cost'], scenario['Energy Production'],
                total_lifetime, construction_years, discount_rate
            )

            results.append({
                'Parameter': scenario['Parameter'],
                'Variation': scenario['Variation'],
                'LCoE': lcoe,
                'Change Percentage': (lcoe - base_lcoe) / base_lcoe * 100
            })

        # 保存结果到session_state
        results_df = pd.DataFrame(results)
        st.session_state.sensitivity_params['sensitivity_results'] = results_df

    # 显示保存的结果（如果存在）
    if params.get('sensitivity_results') is not None:
        results_df = params['sensitivity_results']

        st.subheader(t["sensitivity_results"])
        st.dataframe(results_df.style.format({
            'LCoE': '{:.2f}',
            'Change Percentage': '{:+.1f}%'
        }))

        # 可视化
        st.subheader(t["sensitivity_chart"])

        fig, ax = plt.subplots(figsize=(10, 6))

        # 为不同参数设置不同颜色
        if st.session_state.language == "中文":
            param_names = ['投资成本', '运营成本', '发电量']
            xlabel = '参数变化率 (%)'
            ylabel = 'LCoE (货币单位/MWh)'
            title = 'LCoE敏感性分析'
            base_label = '基准LCoE'
        else:
            param_names = ['Investment Cost', 'O&M Cost', 'Energy Production']
            xlabel = 'Parameter Variation (%)'
            ylabel = 'LCoE (Currency/MWh)'
            title = 'LCoE Sensitivity Analysis'
            base_label = 'Base LCoE'

        colors = {param_names[0]: 'red', param_names[1]: 'blue', param_names[2]: 'green'}

        for param in param_names:
            param_data = results_df[results_df['Parameter'] == param]
            changes = [float(x.strip('%')) for x in param_data['Variation']]
            lcoe_values = param_data['LCoE']

            ax.plot(changes, lcoe_values, 'o-', label=param, color=colors[param], linewidth=2)

        # 计算当前基础LCoE
        current_base_lcoe = calculate_lcoe(
            base_investment, base_opex, base_energy,
            total_lifetime, construction_years, discount_rate
        )
        ax.axhline(y=current_base_lcoe, color='black', linestyle='--', alpha=0.7, label=base_label)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.legend()
        ax.grid(True, alpha=0.3)

        st.pyplot(fig)

        # 下载功能区域
        st.markdown("---")
        st.subheader("💾 " + t["export_section"])

        col1, col2 = st.columns(2)

        with col1:
            # 下载敏感性分析数据
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_filename = f"sensitivity_analysis_{timestamp}.csv"
            csv_text = t["download_data"]
            st.markdown(get_table_download_link(results_df, csv_filename, csv_text), unsafe_allow_html=True)

        with col2:
            # 下载敏感性分析图表
            png_filename = f"sensitivity_chart_{timestamp}.png"
            png_text = t["download_chart"]
            st.markdown(get_image_download_link(fig, png_filename, png_text), unsafe_allow_html=True)


def multi_scenario_comparison(t):
    """多方案比较模式"""
    st.header(t["multi_scenario_title"])

    # 添加重置按钮
    col1, col2, col3 = st.columns([3, 1, 1])
    with col2:
        if st.button("🔁 重置参数" if st.session_state.language == "中文" else "🔁 Reset Parameters",
                     key="reset_multi_params"):
            st.session_state.multiscenario_params = {
                'num_scenarios': 3,
                'scenarios': [],
                'construction_years': 1,
                'discount_rate': 10.0,
                'comparison_results': None
            }
            st.rerun()

    # 恢复保存的参数
    params = st.session_state.multiscenario_params

    st.info(t["multi_scenario_info"])

    # 方案数量选择
    num_scenarios = st.number_input(t["num_scenarios"], min_value=2, max_value=10, value=params['num_scenarios'])

    # 初始化scenarios数组
    if len(params.get('scenarios', [])) != num_scenarios:
        # 如果方案数量变化，重新初始化
        scenarios = []
        for i in range(num_scenarios):
            scenarios.append({
                'Name': f"{'方案' if st.session_state.language == '中文' else 'Scenario'}{i + 1}",
                'Investment Cost': 800000000.0 + i * 200000000.0,
                'O&M Cost': 30000000.0 + i * 10000000.0,
                'Energy Production': 1500000.0 + i * 500000.0,
                'Lifetime': 25 + i * 5
            })
        st.session_state.multiscenario_params['scenarios'] = scenarios
        st.session_state.multiscenario_params['num_scenarios'] = num_scenarios
    else:
        scenarios = params['scenarios']

    # 显示各方案输入
    for i in range(num_scenarios):
        st.subheader(f"{'方案' if st.session_state.language == '中文' else 'Scenario'} {i + 1}")

        col1, col2 = st.columns(2)

        with col1:
            scenario_name = st.text_input(
                f"{t['scenario_name']} {i + 1}",
                value=scenarios[i]['Name'] if i < len(
                    scenarios) else f"{'方案' if st.session_state.language == '中文' else 'Scenario'}{i + 1}",
                key=f"name_{i}"
            )
            investment = st.number_input(
                f"{'投资成本' if st.session_state.language == '中文' else 'Investment Cost'} {i + 1}",
                min_value=0.0,
                value=scenarios[i]['Investment Cost'] if i < len(scenarios) else 800000000.0 + i * 200000000.0,
                key=f"inv_{i}"
            )
            opex = st.number_input(
                f"{'运营成本' if st.session_state.language == '中文' else 'O&M Cost'} {i + 1}",
                min_value=0.0,
                value=scenarios[i]['O&M Cost'] if i < len(scenarios) else 30000000.0 + i * 10000000.0,
                key=f"opex_{i}"
            )

        with col2:
            energy = st.number_input(
                f"{'发电量' if st.session_state.language == '中文' else 'Energy Production'} {i + 1}",
                min_value=0.0,
                value=scenarios[i]['Energy Production'] if i < len(scenarios) else 1500000.0 + i * 500000.0,
                key=f"energy_{i}"
            )
            lifetime = st.number_input(
                f"{'生命周期' if st.session_state.language == '中文' else 'Lifetime'} {i + 1}",
                min_value=1,
                value=scenarios[i]['Lifetime'] if i < len(scenarios) else 25 + i * 5,
                key=f"life_{i}"
            )

        # 更新scenario数据
        if i < len(scenarios):
            scenarios[i].update({
                'Name': scenario_name,
                'Investment Cost': investment,
                'O&M Cost': opex,
                'Energy Production': energy,
                'Lifetime': lifetime
            })

    # 公共参数
    st.subheader(t["common_params"])
    construction_years = st.number_input(
        f"{'建设期' if st.session_state.language == '中文' else 'Construction Period'} (years)",
        min_value=1,
        value=params['construction_years']
    )
    discount_rate = st.slider(
        t["discount_rate"],
        min_value=1.0,
        max_value=20.0,
        value=params['discount_rate']
    ) / 100

    if st.button(t["compare_button"], type="primary", key="compare_scenarios"):
        # 保存当前参数到session_state
        st.session_state.multiscenario_params.update({
            'num_scenarios': num_scenarios,
            'scenarios': scenarios,
            'construction_years': construction_years,
            'discount_rate': discount_rate * 100  # 保存原始值
        })

        # 计算各方案LCoE
        comparison_results = []

        for scenario in scenarios:
            lcoe = calculate_lcoe(
                scenario['Investment Cost'], scenario['O&M Cost'], scenario['Energy Production'],
                scenario['Lifetime'], construction_years, discount_rate
            )

            # 计算其他指标
            total_cost = scenario['Investment Cost'] + scenario['O&M Cost'] * (
                        scenario['Lifetime'] - construction_years)
            cost_per_mw = scenario['Investment Cost'] / (scenario['Energy Production'] / 8760 * 1000) if scenario[
                                                                                                             'Energy Production'] > 0 else 0

            comparison_results.append({
                'Scenario Name': scenario['Name'],
                'LCoE': lcoe,
                'Total Investment': scenario['Investment Cost'],
                'Annual O&M Cost': scenario['O&M Cost'],
                'Annual Energy': scenario['Energy Production'],
                'Cost per MW': cost_per_mw,
                'Project Lifetime': scenario['Lifetime']
            })

        # 保存结果到session_state
        results_df = pd.DataFrame(comparison_results)
        results_df = results_df.sort_values('LCoE')
        st.session_state.multiscenario_params['comparison_results'] = results_df

    # 显示保存的结果（如果存在）
    if params.get('comparison_results') is not None:
        results_df = params['comparison_results']

        st.subheader(t["comparison_results"])
        st.dataframe(results_df.style.format({
            'LCoE': '{:.2f}',
            'Total Investment': '{:,.0f}',
            'Annual O&M Cost': '{:,.0f}',
            'Annual Energy': '{:,.0f}',
            'Cost per MW': '{:,.0f}'
        }))

        # 可视化比较
        st.subheader(t["comparison_charts"])

        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))

        # 根据语言设置标签
        if st.session_state.language == "中文":
            lcoe_label = 'LCoE (货币单位/MWh)'
            lcoe_title = '各方案LCoE比较'
            cost_label = '成本 (货币单位)'
            cost_title = '成本构成比较'
            energy_label = '年发电量 (GWh)'
            energy_title = '年发电量比较'
            cost_per_mw_label = '单位投资成本 (千货币单位/MW)'
            cost_per_mw_title = '单位容量投资成本比较'
            investment_label = '投资成本'
            opex_label = '总运营成本'
        else:
            lcoe_label = 'LCoE (Currency/MWh)'
            lcoe_title = 'LCoE Comparison by Scenario'
            cost_label = 'Cost (Currency)'
            cost_title = 'Cost Composition Comparison'
            energy_label = 'Annual Energy (GWh)'
            energy_title = 'Annual Energy Production Comparison'
            cost_per_mw_label = 'Cost per Capacity (Thousand Currency/MW)'
            cost_per_mw_title = 'Cost per Capacity Comparison'
            investment_label = 'Investment Cost'
            opex_label = 'Total O&M Cost'

        # LCoE比较
        names = results_df['Scenario Name']
        lcoe_values = results_df['LCoE']

        bars = ax1.bar(names, lcoe_values, color=['#1f77b4', '#ff7f0e', '#2ca02c'][:len(names)])
        ax1.set_ylabel(lcoe_label)
        ax1.set_title(lcoe_title)
        ax1.tick_params(axis='x', rotation=45)

        # 在柱状图上添加数值
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2., height,
                     f'{height:.1f}', ha='center', va='bottom')

        # 成本构成比较
        investment_costs = results_df['Total Investment']
        annual_opex_costs = results_df['Annual O&M Cost'] * results_df['Project Lifetime']

        x = range(len(names))
        width = 0.35

        ax2.bar(x, investment_costs, width, label=investment_label, color='lightblue')
        ax2.bar(x, annual_opex_costs, width, bottom=investment_costs, label=opex_label, color='lightcoral')

        ax2.set_ylabel(cost_label)
        ax2.set_title(cost_title)
        ax2.set_xticks(x)
        ax2.set_xticklabels(names, rotation=45)
        ax2.legend()

        # 发电量比较
        energy_values = results_df['Annual Energy'] / 1000  # 转换为GWh

        ax3.bar(names, energy_values, color='lightgreen')
        ax3.set_ylabel(energy_label)
        ax3.set_title(energy_title)
        ax3.tick_params(axis='x', rotation=45)

        # 单位投资成本比较
        cost_per_mw = results_df['Cost per MW'] / 1000  # 转换为千货币单位/MW

        ax4.bar(names, cost_per_mw, color='orange')
        ax4.set_ylabel(cost_per_mw_label)
        ax4.set_title(cost_per_mw_title)
        ax4.tick_params(axis='x', rotation=45)

        plt.tight_layout()
        st.pyplot(fig)

        # 下载功能区域
        st.markdown("---")
        st.subheader("💾 " + t["export_section"])

        col1, col2 = st.columns(2)

        with col1:
            # 下载方案比较数据
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_filename = f"scenario_comparison_{timestamp}.csv"
            csv_text = t["download_data"]
            st.markdown(get_table_download_link(results_df, csv_filename, csv_text), unsafe_allow_html=True)

        with col2:
            # 下载方案比较图表
            png_filename = f"scenario_charts_{timestamp}.png"
            png_text = t["download_chart"]
            st.markdown(get_image_download_link(fig, png_filename, png_text), unsafe_allow_html=True)

        # 额外的Excel下载按钮
        st.markdown("---")
        excel_data = {
            "方案比较": results_df,
            "成本构成分析": pd.DataFrame({
                "方案": results_df['Scenario Name'],
                "投资成本": results_df['Total Investment'],
                "总运营成本": results_df['Annual O&M Cost'] * results_df['Project Lifetime'],
                "LCoE": results_df['LCoE']
            })
        }

        excel_filename = f"scenario_comparison_{timestamp}.xlsx"
        excel_text = t["download_all"]
        st.markdown(get_excel_download_link(excel_data, excel_filename, excel_text), unsafe_allow_html=True)


def about_lcoe(t):
    """关于LCoE的说明"""
    st.header(t["about_title"])

    if st.session_state.language == "中文":
        st.markdown("""
        ### 什么是LCoE？

        **平准化度电成本（Levelized Cost of Energy, LCoE）** 是衡量发电项目经济性的关键指标，
        表示在项目生命周期内，每发一度电的平均成本。

        ### 计算公式

        $$LCoE = \\frac{\\sum_{t=1}^{n}\\frac{I_t + M_t}{(1+r)^t}}{\\sum_{t=1}^{n}\\frac{E_t}{(1+r)^t}}$$

        其中：
        - $I_t$ = 第t年的投资成本
        - $M_t$ = 第t年的运营维护成本
        - $E_t$ = 第t年的发电量
        - $r$ = 折现率
        - $n$ = 项目生命周期

        ### 应用场景

        LCoE广泛应用于：
        - 不同发电技术的经济性比较
        - 可再生能源项目投资决策
        - 电力项目政策制定和规划
        - 项目可行性研究

        ### 影响因素

        1. **投资成本**：设备购置、建设安装等一次性投入
        2. **运营成本**：燃料、维护、人工等年度费用
        3. **发电量**：设备利用率、容量因数
        4. **折现率**：资金成本、风险溢价
        5. **项目寿命**：设备使用寿命周期
        """)

        # 示例计算
        st.subheader("示例计算")

        example_data = {
            '参数': ['总投资成本', '年运营成本', '年发电量', '项目寿命', '折现率', '计算LCoE'],
            '数值': ['10亿元', '4000万元/年', '200万MWh/年', '30年', '8%', '约65元/MWh'],
            '说明': [
                '风电场建设总投入',
                '包括运维、保险等费用',
                '基于容量因数和装机容量',
                '典型风电项目寿命',
                '行业平均资金成本',
                '平准化度电成本'
            ]
        }

        st.table(pd.DataFrame(example_data))
    else:
        st.markdown("""
        ### What is LCoE?

        **Levelized Cost of Energy (LCoE)** is a key metric for evaluating the economics of power generation projects.
        It represents the average cost per unit of electricity generated over the project's lifetime.

        ### Calculation Formula

        $$LCoE = \\frac{\\sum_{t=1}^{n}\\frac{I_t + M_t}{(1+r)^t}}{\\sum_{t=1}^{n}\\frac{E_t}{(1+r)^t}}$$

        Where:
        - $I_t$ = Investment cost in year t
        - $M_t$ = Operation and maintenance cost in year t
        - $E_t$ = Energy production in year t
        - $r$ = Discount rate
        - $n$ = Project lifetime

        ### Applications

        LCoE is widely used for:
        - Comparing economics of different generation technologies
        - Investment decision making for renewable energy projects
        - Policy making and planning for power projects
        - Project feasibility studies

        ### Key Factors

        1. **Investment Cost**: Equipment purchase, construction, installation
        2. **Operation Cost**: Fuel, maintenance, labor, etc.
        3. **Energy Production**: Capacity factor, utilization rate
        4. **Discount Rate**: Cost of capital, risk premium
        5. **Project Lifetime**: Equipment service life
        """)

        # 示例计算
        st.subheader("Example Calculation")

        example_data = {
            'Parameter': ['Total Investment', 'Annual O&M Cost', 'Annual Energy', 'Project Lifetime', 'Discount Rate',
                          'Calculated LCoE'],
            'Value': ['1 Billion', '40 Million/year', '2 Million MWh/year', '30 years', '8%',
                      'Approx. 65 Currency/MWh'],
            'Description': [
                'Total investment for wind farm',
                'Including O&M, insurance, etc.',
                'Based on capacity factor and installed capacity',
                'Typical wind project lifetime',
                'Average industry cost of capital',
                'Levelized cost of electricity'
            ]
        }

        st.table(pd.DataFrame(example_data))


if __name__ == "__main__":
    main()
