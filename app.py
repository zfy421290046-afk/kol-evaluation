import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime

# 设置页面配置
st.set_page_config(
    page_title="上汽大通KOL科学评估系统",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        color: #1E3A8A;
        text-align: center;
        padding-bottom: 20px;
    }
    .sub-header {
        color: #3B82F6;
        font-weight: bold;
        margin-top: 20px;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 15px;
        border-left: 4px solid #3B82F6;
    }
    .score-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        margin: 5px;
    }
    .excellent { background-color: #10B981; color: white; }
    .good { background-color: #3B82F6; color: white; }
    .fair { background-color: #F59E0B; color: white; }
    .poor { background-color: #EF4444; color: white; }
</style>
""", unsafe_allow_html=True)

# 标题
st.markdown("<h1 class='main-header'>上汽大通KOL/车主科学评估系统</h1>", unsafe_allow_html=True)
st.markdown("### 五维评估模型 + 量化价值测算")

# 创建侧边栏
with st.sidebar:
    st.image("https://img.js.design/assets/aiDesign/65a5c03fa4f0d60a37115790.png", width=150)
    st.markdown("### 📋 评估流程")
    st.markdown("""
    1. **大区提报** - 提交账号信息与推荐理由
    2. **初筛与背调** - 核查数据真实性、内容合规性
    3. **五维评估会审** - 多部门联合评分
    4. **反馈与确认** - 3个工作日内反馈结果
    
    ⏱️ 总评估时间: 3-5个工作日
    """)
    
    st.markdown("---")
    st.markdown("### ⚙️ 评估参数设置")
    st.markdown("**权重配置**")
    industry_weight = st.slider("产业契合度权重", 0.0, 0.5, 0.3, 0.05)
    content_weight = st.slider("内容质量权重", 0.0, 0.5, 0.25, 0.05)
    data_weight = st.slider("数据表现权重", 0.0, 0.5, 0.2, 0.05)
    commercial_weight = st.slider("商业价值权重", 0.0, 0.5, 0.15, 0.05)
    cooperation_weight = st.slider("合作意愿权重", 0.0, 0.5, 0.1, 0.05)
    
    # 验证权重总和为1
    total_weight = industry_weight + content_weight + data_weight + commercial_weight + cooperation_weight
    if abs(total_weight - 1.0) > 0.01:
        st.warning(f"权重总和应为1，当前为{total_weight:.2f}，已自动调整")
        # 自动归一化
        industry_weight = industry_weight / total_weight
        content_weight = content_weight / total_weight
        data_weight = data_weight / total_weight
        commercial_weight = commercial_weight / total_weight
        cooperation_weight = cooperation_weight / total_weight

# 创建标签页
tab1, tab2, tab3 = st.tabs(["📝 基本信息录入", "📊 五维评估打分", "📈 评估结果与报告"])

# 标签页1: 基本信息录入
with tab1:
    st.markdown("<h3 class='sub-header'>1. 账号基本信息</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        account_name = st.text_input("达人/账号名称", placeholder="例如：龙腾虎跃（龙兽医）")
        platform = st.selectbox("主要平台", ["抖音", "快手", "小红书", "B站", "视频号", "其他"])
        account_type = st.selectbox("账号类型", ["车主型KOL", "产业KOL", "区域网红", "垂直媒体"])
        region = st.selectbox("所在区域", ["云南", "新疆", "四川", "湖北", "黑龙江", "内蒙古", "广西", 
                                          "山东", "湖南", "贵州", "广东", "河南", "辽宁", "安徽", 
                                          "福建", "海南", "重庆", "西藏", "浙江", "江苏", "其他"])
        
    with col2:
        followers = st.number_input("粉丝量（万）", min_value=0.0, value=10.0, step=0.1)
        avg_views = st.number_input("近15条视频平均播放量（万）", min_value=0.0, value=10.0, step=0.1)
        engagement_rate = st.slider("平均互动率（%）", 0.0, 50.0, 3.0, 0.1)
        target_audience_match = st.slider("目标人群匹配度（20-40岁男性%）", 0, 100, 60)
    
    st.markdown("<h3 class='sub-header'>2. 产业与内容信息</h3>", unsafe_allow_html=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        industry = st.selectbox("主要关联产业", [
            "农业/农场", "牧业/畜牧业", "渔业/水产", "工程建设", "矿产勘探", 
            "林业/木材", "茶叶/咖啡", "花卉/园艺", "水果种植", "电力/新能源", 
            "商贸/物流", "其他"
        ])
        
        content_scenario = st.text_area("内容场景描述", 
            placeholder="例如：皮卡运输茶叶、工程物料运输、牧场饲草料配送等",
            height=100)
    
    with col4:
        content_style = st.multiselect("内容风格特点", [
            "真实接地气", "专业讲解", "故事叙事", "幽默搞笑", 
            "知识科普", "视觉震撼", "情感共鸣", "实用教程"
        ])
        
        content_quality = st.select_slider("内容制作水平", 
            options=["基础", "一般", "良好", "优秀", "专业级"],
            value="良好")
    
    # 商业信息部分
    st.markdown("<h3 class='sub-header'>3. 商业合作信息</h3>", unsafe_allow_html=True)
    
    col5, col6 = st.columns(2)
    
    with col5:
        previous_collabs = st.number_input("历史商业合作次数", min_value=0, value=2)
        quote_price = st.number_input("报价（元）", min_value=0, value=5000)
        
    with col6:
        cooperation_willingness = st.slider("合作意愿度", 1, 10, 8)
        long_term_potential = st.checkbox("有长期合作潜力")
        brand_alignment = st.checkbox("认同品牌理念")

# 标签页2: 五维评估打分
with tab2:
    st.markdown("<h3 class='sub-header'>五维评估模型打分</h3>", unsafe_allow_html=True)
    
    # 每个维度的详细评分标准
    st.markdown("""
    <div class='metric-card'>
    <b>评分标准：</b><br>
    1-2分: 差 (不符合要求)<br>
    3-4分: 一般 (基本符合)<br>
    5-6分: 良好 (符合要求)<br>
    7-8分: 优秀 (超出预期)<br>
    9-10分: 卓越 (行业标杆)
    </div>
    """, unsafe_allow_html=True)
    
    # 产业契合度评估
    st.markdown("#### 1. 产业契合度评估")
    col7, col8 = st.columns([3, 1])
    
    with col7:
        industry_relevance = st.slider(
            "内容与本地重点产业的关联度", 
            1, 10, 7,
            help="内容场景是否与本地重点产业（如茶业、渔业、工程）强相关"
        )
        scenario_naturalness = st.slider(
            "产品植入的自然度", 
            1, 10, 6,
            help="能否自然展示皮卡作为创富工具的属性"
        )
        industry_expertise = st.slider(
            "产业专业度", 
            1, 10, 6,
            help="对所在产业的了解深度和专业性"
        )
    
    with col8:
        industry_score = (industry_relevance + scenario_naturalness + industry_expertise) / 3
        st.metric("产业契合度得分", f"{industry_score:.1f}/10.0")
    
    # 内容质量评估
    st.markdown("#### 2. 内容质量评估")
    col9, col10 = st.columns([3, 1])
    
    with col9:
        creativity = st.slider(
            "创意与创新性", 
            1, 10, 7,
            help="视频创意、叙事方式是否新颖"
        )
        production_quality = st.slider(
            "制作水准", 
            1, 10, 6,
            help="拍摄、剪辑、画面质量"
        )
        authenticity = st.slider(
            "真实性与接地气程度", 
            1, 10, 8,
            help="内容是否真实、符合'奋斗者'品牌调性"
        )
    
    with col10:
        content_score = (creativity + production_quality + authenticity) / 3
        st.metric("内容质量得分", f"{content_score:.1f}/10.0")
    
    # 数据表现评估
    st.markdown("#### 3. 数据表现评估")
    col11, col12 = st.columns([3, 1])
    
    with col11:
        engagement_score = st.slider(
            "粉丝活跃度", 
            1, 10, 
            int(min(10, max(1, engagement_rate * 2))),
            help="基于互动率、完播率等指标"
        )
        audience_match_score = st.slider(
            "目标人群匹配度", 
            1, 10, 
            int(target_audience_match / 10),
            help="粉丝画像与目标人群（20-40岁男性）的匹配度"
        )
        growth_potential = st.slider(
            "增长潜力", 
            1, 10, 6,
            help="账号的增长趋势和潜力"
        )
    
    with col12:
        data_score = (engagement_score + audience_match_score + growth_potential) / 3
        st.metric("数据表现得分", f"{data_score:.1f}/10.0")
    
    # 商业价值评估
    st.markdown("#### 4. 商业价值评估")
    col13, col14 = st.columns([3, 1])
    
    with col13:
        # 计算CPV
        if avg_views > 0:
            cpv = quote_price / (avg_views * 10000)
        else:
            cpv = 0
            
        cpv_score = st.slider(
            "性价比评分", 
            1, 10, 
            max(1, min(10, int(10 - cpv * 1000))),
            help=f"基于CPV计算：{cpv:.4f}元/播放"
        )
        
        previous_collab_quality = st.slider(
            "历史合作内容质量", 
            1, 10, 6,
            help="以往商业合作的内容质量评估"
        )
        
        roi_potential = st.slider(
            "投资回报潜力", 
            1, 10, 7,
            help="基于账号影响力预期的ROI潜力"
        )
    
    with col14:
        commercial_score = (cpv_score + previous_collab_quality + roi_potential) / 3
        st.metric("商业价值得分", f"{commercial_score:.1f}/10.0")
    
    # 合作意愿评估
    st.markdown("#### 5. 合作意愿评估")
    col15, col16 = st.columns([3, 1])
    
    with col15:
        brand_affinity = st.slider(
            "品牌认同度", 
            1, 10, 
            cooperation_willingness,
            help="对品牌与产品的认同度"
        )
        
        collaboration_flexibility = st.slider(
            "内容共创配合度", 
            1, 10, 7,
            help="内容共创的意愿和灵活性"
        )
        
        long_term_commitment = st.slider(
            "长期合作意愿", 
            1, 10, 
            8 if long_term_potential else 5,
            help="长期合作的潜力和意愿"
        )
    
    with col16:
        cooperation_score = (brand_affinity + collaboration_flexibility + long_term_commitment) / 3
        st.metric("合作意愿得分", f"{cooperation_score:.1f}/10.0")

# 标签页3: 评估结果与报告
with tab3:
    # 计算综合得分
    weighted_score = (
        industry_score * industry_weight +
        content_score * content_weight +
        data_score * data_weight +
        commercial_score * commercial_weight +
        cooperation_score * cooperation_weight
    )
    
    # 评估等级
    if weighted_score >= 8.5:
        grade = "卓越"
        grade_class = "excellent"
        recommendation = "✅ 强烈推荐 - 优先合作"
    elif weighted_score >= 7.0:
        grade = "优秀"
        grade_class = "good"
        recommendation = "✅ 推荐合作"
    elif weighted_score >= 5.0:
        grade = "良好"
        grade_class = "fair"
        recommendation = "⚠️ 条件性推荐 - 需优化部分维度"
    else:
        grade = "待改进"
        grade_class = "poor"
        recommendation = "❌ 暂不推荐 - 需全面提升"
    
    # 顶部汇总信息
    col17, col18, col19, col20 = st.columns(4)
    
    with col17:
        st.metric("综合得分", f"{weighted_score:.2f}/10.0")
    
    with col18:
        st.markdown(f'<span class="score-badge {grade_class}">{grade}</span>', unsafe_allow_html=True)
    
    with col19:
        st.metric("评估等级", grade)
    
    with col20:
        st.metric("评估日期", datetime.now().strftime("%Y-%m-%d"))
    
    st.markdown(f"**评估建议:** {recommendation}")
    
    # 创建雷达图
    st.markdown("<h3 class='sub-header'>五维评估雷达图</h3>", unsafe_allow_html=True)
    
    categories = ['产业契合度', '内容质量', '数据表现', '商业价值', '合作意愿']
    scores = [industry_score, content_score, data_score, commercial_score, cooperation_score]
    weights = [industry_weight * 100, content_weight * 100, data_weight * 100, 
               commercial_weight * 100, cooperation_weight * 100]
    
    fig = go.Figure()
    
    # 添加得分雷达图
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=categories,
        fill='toself',
        name='实际得分',
        line_color='#3B82F6',
        fillcolor='rgba(59, 130, 246, 0.3)'
    ))
    
    # 添加权重雷达图
    fig.add_trace(go.Scatterpolar(
        r=weights,
        theta=categories,
        fill='toself',
        name='权重分配(%)',
        line_color='#10B981',
        fillcolor='rgba(16, 185, 129, 0.1)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10]
            )),
        showlegend=True,
        title="五维评估雷达图",
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # 详细得分表格
    st.markdown("<h3 class='sub-header'>详细评估结果</h3>", unsafe_allow_html=True)
    
    evaluation_data = {
        '评估维度': categories,
        '得分': scores,
        '权重(%)': weights,
        '加权得分': [scores[i] * weights[i] / 100 for i in range(5)],
        '评估要点': [
            f"产业关联度: {industry_relevance}/10, 自然度: {scenario_naturalness}/10, 专业度: {industry_expertise}/10",
            f"创意性: {creativity}/10, 制作水准: {production_quality}/10, 真实性: {authenticity}/10",
            f"活跃度: {engagement_score}/10, 人群匹配: {audience_match_score}/10, 增长潜力: {growth_potential}/10",
            f"性价比: {cpv_score}/10, 历史合作质量: {previous_collab_quality}/10, ROI潜力: {roi_potential}/10",
            f"品牌认同: {brand_affinity}/10, 配合度: {collaboration_flexibility}/10, 长期意愿: {long_term_commitment}/10"
        ]
    }
    
    df_evaluation = pd.DataFrame(evaluation_data)
    st.dataframe(df_evaluation, use_container_width=True)
    
    # 量化价值测算
    st.markdown("<h3 class='sub-header'>量化价值测算</h3>", unsafe_allow_html=True)
    
    col21, col22 = st.columns(2)
    
    with col21:
        st.markdown("#### 植入价值测算公式")
        st.latex(r'''\text{植入价值} = \text{预估植入播放量} \times \text{CPV参考值}''')
        st.latex(r'''\text{预估植入播放量} = \text{平均播放量} \times \text{合作承诺系数} \times \text{植入时长系数}''')
        
        # 参数设置
        commitment_coefficient = st.slider("合作承诺系数", 0.0, 1.0, 0.8, 0.05)
        duration_coefficient = st.selectbox("植入时长系数", 
            options=[("0-15秒", 0.35), ("16-30秒", 0.5), ("30秒以上", 1.0)],
            format_func=lambda x: x[0])
        
        duration_coefficient_value = duration_coefficient[1]
        cpv_reference = 0.04  # 固定CPV参考值
    
    with col22:
        st.markdown("#### 计算结果")
        
        # 计算
        estimated_views = avg_views * 10000 * commitment_coefficient * duration_coefficient_value
        implant_value = estimated_views * cpv_reference
        
        st.metric("预估植入播放量", f"{estimated_views:,.0f}")
        st.metric("CPV参考值", f"¥{cpv_reference:.3f}")
        st.metric("测算植入价值", f"¥{implant_value:,.0f}")
        st.metric("报价/测算价值比", f"{quote_price / implant_value:.2f}" if implant_value > 0 else "N/A")
    
    # 生成评估报告
    st.markdown("<h3 class='sub-header'>评估报告</h3>", unsafe_allow_html=True)
    
    if st.button("📄 生成详细评估报告"):
        # 创建报告
        report = f"""
        # 上汽大通KOL/车主评估报告
        
        ## 基本信息
        - **账号名称**: {account_name or "未填写"}
        - **平台**: {platform}
        - **类型**: {account_type}
        - **区域**: {region}
        - **粉丝量**: {followers:.1f}万
        - **平均播放量**: {avg_views:.1f}万
        
        ## 综合评估结果
        - **综合得分**: {weighted_score:.2f}/10.0
        - **评估等级**: {grade}
        - **评估建议**: {recommendation}
        
        ## 各维度得分
        {df_evaluation.to_markdown(index=False)}
        
        ## 量化价值测算
        - **测算植入价值**: ¥{implant_value:,.0f}
        - **报价**: ¥{quote_price:,.0f}
            - **报价/价值比**: {f"{quote_price / implant_value:.2f}" if implant_value > 0 else "N/A"}
        
        ## 评估结论
        基于五维评估模型，该账号{'综合表现优秀，建议合作' if weighted_score >= 7.0 else '表现一般，需谨慎评估' if weighted_score >= 5.0 else '表现不佳，不建议合作'}。
        
        ---
        *报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
        """
        
        st.download_button(
            label="📥 下载评估报告",
            data=report,
            file_name=f"评估报告_{account_name or '未知账号'}_{datetime.now().strftime('%Y%m%d')}.md",
            mime="text/markdown"
        )
    
    # 历史评估记录
    st.markdown("<h3 class='sub-header'>评估记录</h3>", unsafe_allow_html=True)
    
    if 'evaluation_history' not in st.session_state:
        st.session_state.evaluation_history = []
    
    if st.button("💾 保存本次评估"):
        record = {
            'date': datetime.now().strftime("%Y-%m-%d %H:%M"),
            'account': account_name or "未命名",
            'score': weighted_score,
            'grade': grade,
            'industry': industry,
            'region': region
        }
        st.session_state.evaluation_history.append(record)
        st.success("评估记录已保存！")
    
    if st.session_state.evaluation_history:
        history_df = pd.DataFrame(st.session_state.evaluation_history)
        st.dataframe(history_df, use_container_width=True)

# 底部信息
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6B7280; font-size: 0.9em;">
    <p>上汽大通营销中心 · 媒介公关部</p>
    <p>评估标准依据《区域KOL/车主合作评估测算表》制定 | 业务对接人：媒介公关-汪丽/王丽雪</p>
    <p>© 2024 上汽大通MAXUS. 为年轻奋斗者创富，为美好生活开路。</p>
</div>
""", unsafe_allow_html=True)
