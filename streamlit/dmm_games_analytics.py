# ============================================================
# DMM GAMES Intelligence Hub
# Streamlit in Snowflake アプリ
# EXNOA / 合同会社EXNOA 向け Snowflake デモ
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import requests
from snowflake.snowpark.context import get_active_session

# ---- ページ設定 ----
st.set_page_config(
    page_title="DMM GAMES Intelligence Hub",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---- カスタムCSS ----
st.markdown("""
<style>
    /* ヘッダー */
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0f172a 100%);
        padding: 24px 32px;
        border-radius: 12px;
        margin-bottom: 24px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #94a3b8;
        margin: 4px 0 0 0;
        font-size: 0.95rem;
    }
    .badge {
        display: inline-block;
        background: #3b82f6;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-left: 8px;
    }
    /* KPIカード */
    .kpi-card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        color: #38bdf8;
    }
    .kpi-label {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 4px;
    }
    .kpi-delta-pos { color: #4ade80; font-size: 0.9rem; font-weight: 600; }
    .kpi-delta-neg { color: #f87171; font-size: 0.9rem; font-weight: 600; }
    /* AI回答 */
    .ai-response {
        background: linear-gradient(135deg, #0f2744, #1a365d);
        border: 1px solid #3b82f6;
        border-radius: 12px;
        padding: 20px;
        color: #e2e8f0;
        line-height: 1.7;
    }
    .ai-label {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #3b82f6;
        color: white;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.8rem;
        font-weight: 700;
        margin-bottom: 12px;
    }
    /* チャット */
    .chat-user {
        background: #1e3a5f;
        border-radius: 12px 12px 4px 12px;
        padding: 12px 16px;
        margin: 8px 0;
        color: #e2e8f0;
        margin-left: 20%;
    }
    .chat-ai {
        background: #0f2744;
        border: 1px solid #334155;
        border-radius: 12px 12px 12px 4px;
        padding: 12px 16px;
        margin: 8px 0;
        color: #e2e8f0;
        margin-right: 20%;
    }
    /* タブスタイル */
    div[data-testid="stTabs"] button {
        font-weight: 600;
    }
    /* テーブル */
    .styled-table {
        width: 100%;
        border-collapse: collapse;
    }
    .styled-table th {
        background: #1e293b;
        color: #94a3b8;
        padding: 10px;
        text-align: left;
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .styled-table td {
        padding: 9px 10px;
        border-bottom: 1px solid #1e293b;
        font-size: 0.9rem;
    }
    .styled-table tr:hover td { background: #1e293b; }
</style>
""", unsafe_allow_html=True)

# ---- Snowflake セッション ----
session = get_active_session()

# ---- カラーパレット（ゲーム別） ----
GAME_COLORS = {
    "刀剣乱舞ONLINE":                       "#E8B4A0",
    "艦隊これくしょん -艦これ-":              "#4A7FA5",
    "神姫PROJECT":                           "#8B5CF6",
    "御城プロジェクト:RE〜CASTLE DEFENSE〜":  "#059669",
    "FLOWER KNIGHT GIRL":                    "#F59E0B",
    "千年戦争アイギス":                       "#DC2626",
    "コードギアス 反逆のルルーシュ ロストストーリーズ": "#1D4ED8",
    "文豪とアルケミスト":                     "#7C3AED",
}

# ---- ヘルパー関数 ----
@st.cache_data(ttl=300)
def run_query(sql: str) -> pd.DataFrame:
    return session.sql(sql).to_pandas()

def fmt_number(n, suffix=""):
    if n is None:
        return "—"
    if n >= 1e8:
        return f"¥{n/1e8:.1f}億{suffix}"
    if n >= 1e4:
        return f"{n/1e4:.1f}万{suffix}"
    return f"{n:,.0f}{suffix}"

def fmt_yen(n):
    if n is None:
        return "—"
    return f"¥{n:,.0f}"

# ====================================================================
# ヘッダー
# ====================================================================
st.markdown("""
<div class="main-header">
    <h1>🎮 DMM GAMES Intelligence Hub
        <span class="badge">Powered by Snowflake</span>
    </h1>
    <p>EXNOA / DMM GAMES プラットフォーム データ分析・AIインサイト統合ダッシュボード</p>
</div>
""", unsafe_allow_html=True)

# ====================================================================
# タブ
# ====================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 プラットフォームKPI",
    "🎮 タイトル分析",
    "📣 バナー広告分析",
    "🤖 AI自然言語分析",
    "💬 DMM GAMES AIアシスタント",
])

# ====================================================================
# TAB 1: プラットフォームKPI
# ====================================================================
with tab1:
    st.subheader("DMM GAMESプラットフォーム概況")

    # --- サマリーKPI ---
    kpi_df = run_query("""
        SELECT
            ROUND(AVG(DAU))            AS avg_dau,
            ROUND(AVG(MAU))            AS avg_mau,
            SUM(REVENUE)               AS total_revenue,
            AVG(ARPU)                  AS avg_arpu,
            AVG(ARPPU)                 AS avg_arppu,
            SUM(PAYING_USERS)*1.0 / NULLIF(SUM(DAU),0) AS paying_rate,
            COUNT(DISTINCT GAME_ID)    AS title_count
        FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
        WHERE METRIC_DATE >= DATEADD('month', -3, (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
    """)
    r = kpi_df.iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{fmt_number(r['AVG_DAU'])}</div>
            <div class="kpi-label">日次アクティブユーザー (平均)</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{fmt_number(r['AVG_MAU'])}</div>
            <div class="kpi-label">月次アクティブユーザー (平均)</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{fmt_number(r['TOTAL_REVENUE'])}</div>
            <div class="kpi-label">直近3ヶ月累計売上</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{fmt_yen(round(r['AVG_ARPU'], 0))}</div>
            <div class="kpi-label">平均ARPU</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        prate = r['PAYING_RATE'] * 100 if r['PAYING_RATE'] else 0
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{prate:.1f}%</div>
            <div class="kpi-label">課金率 (平均)</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    col_left, col_right = st.columns([2, 1])

    # 月次売上推移
    with col_left:
        monthly_df = run_query("""
            SELECT
                TO_VARCHAR(DATE_TRUNC('month', m.METRIC_DATE), 'YYYY-MM') AS month,
                g.GAME_NAME,
                SUM(m.REVENUE) / 1e6 AS revenue_m
            FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
            JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID = g.GAME_ID
            GROUP BY 1, 2
            ORDER BY 1, 3 DESC
        """)
        fig = px.area(
            monthly_df, x="MONTH", y="REVENUE_M", color="GAME_NAME",
            title="📈 月次売上推移（タイトル別）",
            labels={"MONTH": "月", "REVENUE_M": "売上（百万円）", "GAME_NAME": "タイトル"},
            color_discrete_map=GAME_COLORS,
            template="plotly_dark"
        )
        fig.update_layout(
            height=360, legend=dict(orientation="h", y=-0.25),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=40, b=80)
        )
        st.plotly_chart(fig, use_container_width=True)

    # ジャンル別売上比率
    with col_right:
        genre_df = run_query("""
            SELECT g.GENRE, SUM(m.REVENUE) AS revenue
            FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
            JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID = g.GAME_ID
            GROUP BY 1
            ORDER BY 2 DESC
        """)
        fig2 = px.pie(
            genre_df, values="REVENUE", names="GENRE",
            title="🎯 ジャンル別売上比率",
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig2.update_layout(
            height=360,
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=40, b=20)
        )
        st.plotly_chart(fig2, use_container_width=True)

    # DAU/MAU比率とARPU推移
    col2l, col2r = st.columns(2)
    with col2l:
        dau_df = run_query("""
            SELECT
                TO_VARCHAR(DATE_TRUNC('month', METRIC_DATE), 'YYYY-MM') AS month,
                ROUND(AVG(DAU)) AS avg_dau,
                ROUND(AVG(MAU)) AS avg_mau
            FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
            GROUP BY 1 ORDER BY 1
        """)
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(x=dau_df["MONTH"], y=dau_df["AVG_DAU"],
            name="DAU", line=dict(color="#38bdf8", width=2.5), fill="tozeroy",
            fillcolor="rgba(56,189,248,0.08)"))
        fig3.add_trace(go.Scatter(x=dau_df["MONTH"], y=dau_df["AVG_MAU"],
            name="MAU", line=dict(color="#818cf8", width=2, dash="dash")))
        fig3.update_layout(
            title="👥 DAU / MAU 月次推移",
            template="plotly_dark", height=300,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h"), margin=dict(t=40, b=20)
        )
        st.plotly_chart(fig3, use_container_width=True)

    with col2r:
        arpu_df = run_query("""
            SELECT
                TO_VARCHAR(DATE_TRUNC('month', m.METRIC_DATE), 'YYYY-MM') AS month,
                g.GAME_NAME,
                ROUND(AVG(m.ARPPU)) AS avg_arppu
            FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
            JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID = g.GAME_ID
            WHERE m.METRIC_DATE >= DATEADD('month', -6, (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
            GROUP BY 1, 2
            ORDER BY 1, 3 DESC
        """)
        fig4 = px.line(
            arpu_df, x="MONTH", y="AVG_ARPPU", color="GAME_NAME",
            title="💰 ARPPU 推移（直近6ヶ月）",
            labels={"AVG_ARPPU": "ARPPU（円）", "MONTH": "月"},
            color_discrete_map=GAME_COLORS,
            template="plotly_dark"
        )
        fig4.update_layout(
            height=300, legend=dict(orientation="h", y=-0.3),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=40, b=80)
        )
        st.plotly_chart(fig4, use_container_width=True)


# ====================================================================
# TAB 2: タイトル分析
# ====================================================================
with tab2:
    st.subheader("ゲームタイトル詳細分析")

    # タイトル選択
    titles_df = run_query("SELECT GAME_ID, GAME_NAME FROM EXNOA_DEMO.DMM_GAMES.GAME_TITLES ORDER BY GAME_ID")
    selected = st.selectbox("分析するタイトルを選択", titles_df["GAME_NAME"].tolist())
    game_id = int(titles_df[titles_df["GAME_NAME"] == selected]["GAME_ID"].iloc[0])

    col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)

    title_kpi = run_query(f"""
        SELECT
            ROUND(AVG(DAU))     AS avg_dau,
            ROUND(AVG(MAU))     AS avg_mau,
            SUM(REVENUE)        AS total_rev,
            ROUND(AVG(ARPU),2)  AS avg_arpu,
            ROUND(AVG(ARPPU),2) AS avg_arppu,
            ROUND(AVG(PAYING_USERS)*100.0/NULLIF(AVG(DAU),0),2) AS pay_rate
        FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
        WHERE GAME_ID = {game_id}
          AND METRIC_DATE >= DATEADD('month', -3, (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
    """)
    tk = title_kpi.iloc[0]

    with col_kpi1:
        st.metric("平均DAU", f"{tk['AVG_DAU']:,.0f}人")
    with col_kpi2:
        st.metric("合計売上（3ヶ月）", fmt_number(tk['TOTAL_REV']))
    with col_kpi3:
        st.metric("平均ARPPU", fmt_yen(tk['AVG_ARPPU']))
    with col_kpi4:
        st.metric("課金率", f"{tk['PAY_RATE']:.2f}%")

    # DAU推移 + ユーザー増減
    c1, c2 = st.columns([2, 1])
    with c1:
        dau_trend = run_query(f"""
            SELECT METRIC_DATE, DAU, NEW_USERS, CHURNED_USERS
            FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
            WHERE GAME_ID = {game_id}
            ORDER BY METRIC_DATE
        """)
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                            subplot_titles=("DAU推移", "新規 vs 離脱ユーザー"))
        fig.add_trace(go.Scatter(x=dau_trend["METRIC_DATE"], y=dau_trend["DAU"],
            name="DAU", line=dict(color="#38bdf8", width=2),
            fill="tozeroy", fillcolor="rgba(56,189,248,0.1)"), row=1, col=1)
        fig.add_trace(go.Bar(x=dau_trend["METRIC_DATE"], y=dau_trend["NEW_USERS"],
            name="新規", marker_color="#4ade80", opacity=0.8), row=2, col=1)
        fig.add_trace(go.Bar(x=dau_trend["METRIC_DATE"], y=-dau_trend["CHURNED_USERS"],
            name="離脱", marker_color="#f87171", opacity=0.8), row=2, col=1)
        fig.update_layout(
            height=400, template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h"), margin=dict(t=40, b=20),
            title=f"📊 {selected} DAU推移 & ユーザー増減"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        # 評価スコア分布
        reviews_df = run_query(f"""
            SELECT RATING, REVIEW_TEXT, REVIEW_DATE, PLATFORM
            FROM EXNOA_DEMO.DMM_GAMES.USER_REVIEWS
            WHERE GAME_ID = {game_id}
            ORDER BY REVIEW_DATE DESC
        """)
        if len(reviews_df) > 0:
            avg_rating = reviews_df["RATING"].mean()
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{"⭐" * round(avg_rating)} {avg_rating:.1f}</div>
                <div class="kpi-label">ユーザー評価平均 ({len(reviews_df)}件)</div>
            </div>""", unsafe_allow_html=True)
            st.markdown("**")

            rating_count = reviews_df["RATING"].value_counts().sort_index(ascending=False)
            fig_r = go.Figure(go.Bar(
                x=rating_count.values,
                y=[f"★{r:.0f}" for r in rating_count.index],
                orientation="h",
                marker_color=["#4ade80" if r >= 4 else "#facc15" if r == 3 else "#f87171"
                              for r in rating_count.index]
            ))
            fig_r.update_layout(
                height=200, template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=10, b=20, l=30, r=20), showlegend=False
            )
            st.plotly_chart(fig_r, use_container_width=True)

    # AI機能: レビュー感情分析 + サマリー
    st.markdown("---")
    st.markdown("### 🤖 Cortex AI — ユーザーレビュー分析")
    st.caption("Snowflake Cortex AI関数（SENTIMENT・COMPLETE）によるレビュー自動分析")

    if len(reviews_df) > 0 and st.button("AIレビュー分析を実行", key="btn_review_ai"):
        with st.spinner("Cortex AIがレビューを分析中..."):
            sentiment_df = run_query(f"""
                SELECT
                    r.REVIEW_ID,
                    r.REVIEW_DATE,
                    r.RATING,
                    r.REVIEW_TEXT,
                    ROUND(SNOWFLAKE.CORTEX.SENTIMENT(r.REVIEW_TEXT), 3) AS sentiment_score
                FROM EXNOA_DEMO.DMM_GAMES.USER_REVIEWS r
                WHERE r.GAME_ID = {game_id}
                ORDER BY r.REVIEW_DATE DESC
            """)

            # サマリー生成
            all_reviews = " / ".join(reviews_df["REVIEW_TEXT"].tolist())
            summary_prompt = f"""あなたはモバイル・PCゲーム業界に精通したシニアUXリサーチャーです。
以下は「{selected}」のユーザーレビューデータです。プロデューサーやマーケティング責任者が戦略判断に使える分析レポートを生成してください。

【レビューデータ】
{all_reviews[:2000]}

【分析フレームワーク — 以下の構造で回答してください】

■ 1. 総合評価サマリー
- NPS（推奨度）の推定: レビュー内容からPromoter/Passive/Detractorの比率を推定
- 主要感情クラスター: ポジティブ・ネガティブ・ニュートラルの割合と代表的な声

■ 2. ユーザーセグメント別インサイト
- ヘビーユーザー（高評価・長文レビュー）の満足要因
- ライトユーザー（低〜中評価）の不満・離脱リスク要因
- 新規ユーザーの初期体験に関する言及

■ 3. 競合・市場文脈での位置づけ
- 同ジャンルの他タイトルと比較した際の差別化ポイント
- ユーザーが暗黙的に比較している競合タイトルの示唆

■ 4. 戦略的アクション提案（優先度順に3つ）
- 各アクションについて: 施策内容 / 対象ユーザーセグメント / 期待されるKPIインパクト（DAU・課金率・レビュー評価への影響） / 実行難易度（高・中・低）

■ 5. リスクアラート
- 放置すると離脱加速につながる兆候があれば警告"""

            summary_res = run_query(f"""
                SELECT SNOWFLAKE.CORTEX.COMPLETE(
                    'claude-4-sonnet',
                    '{summary_prompt.replace("'", "''")}'
                ) AS summary
            """)
            summary_text = summary_res.iloc[0]["SUMMARY"]
            # JSON形式から取り出す
            try:
                summary_text = json.loads(summary_text)["choices"][0]["messages"]
            except Exception:
                pass

            col_s1, col_s2 = st.columns([1, 1])
            with col_s1:
                st.markdown("**感情スコア分析**（-1.0=ネガティブ〜+1.0=ポジティブ）")
                colors = ["#4ade80" if s > 0.2 else "#facc15" if s > -0.1 else "#f87171"
                          for s in sentiment_df["SENTIMENT_SCORE"]]
                fig_s = go.Figure(go.Bar(
                    x=sentiment_df["SENTIMENT_SCORE"],
                    y=[f"レビュー{i+1}" for i in range(len(sentiment_df))],
                    orientation="h",
                    marker_color=colors,
                    text=[f"{s:+.2f}" for s in sentiment_df["SENTIMENT_SCORE"]],
                    textposition="outside"
                ))
                fig_s.update_layout(
                    height=250, template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10, b=20), xaxis=dict(range=[-1.1, 1.1])
                )
                st.plotly_chart(fig_s, use_container_width=True)

            with col_s2:
                st.markdown("**AIレビューサマリー**")
                st.markdown(f"""<div class="ai-response">
                    <div class="ai-label">✨ Cortex AI (claude-4-sonnet)</div>
                    {summary_text}
                </div>""", unsafe_allow_html=True)
    else:
        st.info("「AIレビュー分析を実行」ボタンを押すと、Cortex SENTIMENT・COMPLETEによる自動分析が開始されます。")


# ====================================================================
# TAB 3: バナー広告分析
# ====================================================================
with tab3:
    st.subheader("バナー広告パフォーマンス分析 × Cortex AI")

    # 全体パフォーマンスKPI
    ad_kpi = run_query("""
        SELECT
            SUM(d.IMPRESSIONS)                              AS total_imp,
            SUM(d.CLICKS)                                   AS total_clicks,
            SUM(d.CONVERSIONS)                              AS total_cv,
            SUM(d.SPEND)                                    AS total_spend,
            ROUND(AVG(d.CTR) * 100, 3)                     AS avg_ctr_pct,
            ROUND(AVG(d.CVR) * 100, 3)                     AS avg_cvr_pct,
            ROUND(AVG(d.CPA))                               AS avg_cpa
        FROM EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d
    """)
    ak = ad_kpi.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("総インプレッション", fmt_number(ak["TOTAL_IMP"]))
    with c2: st.metric("平均CTR", f"{ak['AVG_CTR_PCT']:.3f}%")
    with c3: st.metric("平均CVR", f"{ak['AVG_CVR_PCT']:.3f}%")
    with c4: st.metric("平均CPA", fmt_yen(ak["AVG_CPA"]))

    st.markdown("---")
    col_l, col_r = st.columns(2)

    # クリエイティブ種別 × パフォーマンス
    with col_l:
        creative_df = run_query("""
            SELECT
                b.CREATIVE_TYPE   AS creative_type,
                b.DESIGN_STYLE    AS design_style,
                ROUND(AVG(d.CTR)*100, 4) AS avg_ctr,
                ROUND(AVG(d.CVR)*100, 4) AS avg_cvr,
                ROUND(AVG(d.CPA))        AS avg_cpa,
                COUNT(*)                 AS records
            FROM EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d
            JOIN EXNOA_DEMO.DMM_GAMES.AD_BANNERS b ON d.BANNER_ID = b.BANNER_ID
            GROUP BY 1, 2
            ORDER BY avg_ctr DESC
        """)
        fig = px.scatter(
            creative_df, x="AVG_CTR", y="AVG_CVR",
            color="CREATIVE_TYPE", symbol="DESIGN_STYLE", size="RECORDS",
            title="📊 クリエイティブ種別 × CTR/CVR 散布図",
            labels={"AVG_CTR": "平均CTR (%)", "AVG_CVR": "平均CVR (%)",
                    "CREATIVE_TYPE": "クリエイティブ", "DESIGN_STYLE": "デザインスタイル"},
            template="plotly_dark",
            color_discrete_sequence=["#38bdf8", "#f59e0b"]
        )
        fig.update_layout(
            height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)

    # 訴求タイプ × CVR
    with col_r:
        appeal_df = run_query("""
            SELECT
                b.APPEAL_TYPE              AS appeal,
                ROUND(AVG(d.CTR)*100, 4)   AS avg_ctr,
                ROUND(AVG(d.CVR)*100, 4)   AS avg_cvr,
                ROUND(AVG(d.CPA))          AS avg_cpa
            FROM EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d
            JOIN EXNOA_DEMO.DMM_GAMES.AD_BANNERS b ON d.BANNER_ID = b.BANNER_ID
            GROUP BY 1
            ORDER BY avg_cvr DESC
        """)
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name="CTR(%)", x=appeal_df["APPEAL"], y=appeal_df["AVG_CTR"],
            marker_color="#38bdf8", yaxis="y"))
        fig2.add_trace(go.Bar(name="CVR(%)", x=appeal_df["APPEAL"], y=appeal_df["AVG_CVR"],
            marker_color="#f59e0b", yaxis="y"))
        fig2.update_layout(
            title="🎯 訴求タイプ別 CTR / CVR 比較",
            barmode="group", template="plotly_dark", height=340,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h"), margin=dict(t=40, b=20)
        )
        st.plotly_chart(fig2, use_container_width=True)

    # バナー一覧 + AI改善提案
    st.markdown("### 🤖 AI バナーコピー改善提案 — Cortex COMPLETE")
    banner_df = run_query("""
        SELECT
            b.BANNER_ID, b.BANNER_NAME, b.HEADLINE_TEXT, b.CTA_TEXT,
            b.DESIGN_STYLE, b.APPEAL_TYPE, b.CREATIVE_TYPE,
            ROUND(AVG(d.CTR)*100, 4) AS avg_ctr,
            ROUND(AVG(d.CVR)*100, 4) AS avg_cvr,
            ROUND(AVG(d.CPA))        AS avg_cpa
        FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS b
        LEFT JOIN EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d ON b.BANNER_ID = d.BANNER_ID
        GROUP BY 1,2,3,4,5,6,7
        ORDER BY avg_ctr DESC NULLS LAST
        LIMIT 10
    """)
    st.dataframe(
        banner_df[["BANNER_NAME","HEADLINE_TEXT","DESIGN_STYLE","APPEAL_TYPE",
                   "AVG_CTR","AVG_CVR","AVG_CPA"]].rename(columns={
            "BANNER_NAME": "バナー名", "HEADLINE_TEXT": "見出しコピー",
            "DESIGN_STYLE": "デザイン", "APPEAL_TYPE": "訴求",
            "AVG_CTR": "CTR(%)", "AVG_CVR": "CVR(%)", "AVG_CPA": "CPA(¥)"
        }),
use_container_width=True
    )

    # AI改善提案
    low_ctr = banner_df.sort_values("AVG_CTR").iloc[0]
    high_ctr = banner_df.sort_values("AVG_CTR", ascending=False).iloc[0]
    if st.button("低CTRバナーのAI改善提案を生成", key="btn_banner_ai"):
        with st.spinner("Cortex AI が改善提案を生成中..."):
            improve_prompt = f"""あなたはゲーム業界専門のデジタル広告クリエイティブディレクターです。
DMM GAMES（合同会社EXNOA運営）のバナー広告を戦略的に改善する提案を行ってください。

【低パフォーマンスバナー（改善対象）】
- バナー名: {low_ctr['BANNER_NAME']}
- 見出しコピー: {low_ctr['HEADLINE_TEXT']}
- CTA: {low_ctr['CTA_TEXT']}
- デザインスタイル: {low_ctr['DESIGN_STYLE']}
- 訴求タイプ: {low_ctr['APPEAL_TYPE']}
- CTR: {low_ctr['AVG_CTR']:.4f}% / CVR: {low_ctr['AVG_CVR']:.4f}% / CPA: ¥{low_ctr['AVG_CPA']:,.0f}

【高パフォーマンスバナー（ベンチマーク参考）】
- バナー名: {high_ctr['BANNER_NAME']}
- 見出しコピー: {high_ctr['HEADLINE_TEXT']}
- デザインスタイル: {high_ctr['DESIGN_STYLE']}
- 訴求タイプ: {high_ctr['APPEAL_TYPE']}
- CTR: {high_ctr['AVG_CTR']:.4f}% / CVR: {high_ctr['AVG_CVR']:.4f}% / CPA: ¥{high_ctr['AVG_CPA']:,.0f}

【ターゲットユーザーペルソナ】
- 主要層: 25〜45歳男性、二次元コンテンツ・ゲーム愛好家
- 行動特性: キャラクター収集・育成にモチベーション、イベント駆動で復帰、SNS（X/pixiv）で情報収集
- 課金傾向: 限定キャラ・コラボイベントで課金意欲が高まる

【分析フレームワーク — 以下の構造で回答してください】

■ 1. 低パフォーマンスの根本原因分析
- 高CTRバナーとの比較から、コピー・デザイン・訴求軸のどこにギャップがあるか
- ユーザー心理の観点から「なぜクリックされないか」を分析

■ 2. 改善案（3案 — 異なる訴求軸で）
各案について以下を記載:
- コンセプト: 改善の戦略意図
- 見出しコピー案（20字以内）
- サブコピー案（30字以内）
- CTA案
- デザインスタイル・配色の方向性
- 訴求軸: 感情訴求/機能訴求/希少性訴求/社会的証明のいずれか
- 想定CTR改善率と根拠

■ 3. ABテスト設計案
- テスト変数（何を変えるか）と対照群の設定
- 必要サンプルサイズの目安と期間
- 判定基準（何をもって勝ちとするか）

■ 4. クリエイティブ運用の中長期提言
- バナーローテーション戦略（クリエイティブ疲弊対策）
- ユーザーセグメント別出し分けの提案"""

            ai_res = run_query(f"""
                SELECT SNOWFLAKE.CORTEX.COMPLETE(
                    'claude-4-sonnet',
                    '{improve_prompt.replace("'","''")}'
                ) AS result
            """)
            result = ai_res.iloc[0]["RESULT"]
            try:
                result = json.loads(result)["choices"][0]["messages"]
            except Exception:
                pass
            st.markdown(f"""<div class="ai-response">
                <div class="ai-label">✨ Cortex COMPLETE — バナー改善提案</div>
                <strong>対象バナー:</strong> {low_ctr['BANNER_NAME']}<br><br>
                {result.replace(chr(10), "<br>")}
            </div>""", unsafe_allow_html=True)

    # ================================================================
    # バナー画像 AI 分析セクション
    # ================================================================
    st.markdown("---")
    st.markdown("### 🖼️ バナー画像 AI 分析 — TO_FILE × Cortex AI Functions")
    st.caption("Snowflakeステージ上のバナー画像に対して、AI_COMPLETE（マルチモーダル）・AI_CLASSIFY・AI_EXTRACT を実行します。")

    # バナー選択
    img_banners = run_query("""
        SELECT b.BANNER_ID, b.BANNER_NAME, b.BANNER_SIZE, b.IMAGE_PATH,
               b.HEADLINE_TEXT, b.CTA_TEXT, b.DESIGN_STYLE, b.APPEAL_TYPE
        FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS b
        WHERE b.IMAGE_PATH IS NOT NULL
        ORDER BY b.BANNER_ID
    """)

    if len(img_banners) > 0:
        banner_options = {f"[ID:{r['BANNER_ID']}] {r['BANNER_NAME']} ({r['BANNER_SIZE']})": r
                         for _, r in img_banners.iterrows()}
        selected_banner_key = st.selectbox("分析するバナーを選択", list(banner_options.keys()), key="sel_img_banner")
        sel_b = banner_options[selected_banner_key]

        # バナー情報カード
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.metric("サイズ", sel_b["BANNER_SIZE"])
        with col_info2:
            st.metric("デザインスタイル", sel_b["DESIGN_STYLE"])
        with col_info3:
            st.metric("訴求タイプ", sel_b["APPEAL_TYPE"])

        st.markdown(f"**見出し:** {sel_b['HEADLINE_TEXT']}　|　**CTA:** {sel_b['CTA_TEXT']}")

        # --- 3つの分析ボタン ---
        col_btn1, col_btn2, col_btn3 = st.columns(3)

        # ① AI_COMPLETE — マルチモーダル画像分析
        with col_btn1:
            if st.button("🔍 AI画像分析 (COMPLETE)", key="btn_img_complete"):
                with st.spinner("AI_COMPLETE でバナー画像を分析中..."):
                    img_prompt = f"""あなたはゲーム業界専門のデジタル広告クリエイティブアナリストです。
このバナー広告画像を詳細に分析し、以下の観点でレポートしてください。

【分析観点】
1. ビジュアル構成: レイアウト・配色・フォント使い・視線誘導の評価
2. コピーライティング: 見出し・CTAの訴求力、文字の視認性
3. ブランド一貫性: DMM GAMESプラットフォームとしてのトンマナ
4. ターゲット適合度: 25-45歳男性ゲーマーへの訴求力
5. 改善ポイント: CTR向上のための具体的な改善案（3つ）
6. 総合スコア: 100点満点での評価と根拠"""
                    img_res = run_query(f"""
                        SELECT AI_COMPLETE(
                            'claude-4-sonnet',
                            '{img_prompt.replace("'", "''")}',
                            TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{sel_b["IMAGE_PATH"]}')
                        ) AS analysis
                    """)
                    analysis = img_res.iloc[0]["ANALYSIS"]
                    try:
                        analysis = json.loads(analysis)["choices"][0]["messages"]
                    except Exception:
                        pass
                    st.markdown(f"""<div class="ai-response">
                        <div class="ai-label">🔍 AI_COMPLETE — マルチモーダル画像分析</div>
                        {str(analysis).replace(chr(10), "<br>")}
                    </div>""", unsafe_allow_html=True)

        # ② AI_CLASSIFY — 自動分類
        with col_btn2:
            if st.button("🏷️ 自動分類 (CLASSIFY)", key="btn_img_classify"):
                with st.spinner("AI_CLASSIFY でバナーを自動分類中..."):
                    # デザインスタイル分類
                    cls_design = run_query(f"""
                        SELECT AI_CLASSIFY(
                            TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{sel_b["IMAGE_PATH"]}'),
                            ['キャラクター訴求', 'イベント訴求', '機能訴求', '報酬訴求']
                        ) AS design_class
                    """)
                    # 訴求タイプ分類
                    cls_appeal = run_query(f"""
                        SELECT AI_CLASSIFY(
                            TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{sel_b["IMAGE_PATH"]}'),
                            ['感情訴求', '機能訴求', '希少性訴求', '社会的証明']
                        ) AS appeal_class
                    """)
                    # マルチ分類（オブジェクト検出）
                    cls_elements = run_query(f"""
                        SELECT AI_CLASSIFY(
                            TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{sel_b["IMAGE_PATH"]}'),
                            ['キャラクターイラスト', 'テキスト見出し', 'CTAボタン', 'ロゴ', '背景グラデーション', 'イベントバッジ'],
                            {{'output_mode': 'multi'}}
                        ) AS elements
                    """)

                    design_result = cls_design.iloc[0]["DESIGN_CLASS"]
                    appeal_result = cls_appeal.iloc[0]["APPEAL_CLASS"]
                    elements_result = cls_elements.iloc[0]["ELEMENTS"]

                    st.markdown(f"""<div class="ai-response">
                        <div class="ai-label">🏷️ AI_CLASSIFY — 自動分類結果</div>
                        <strong>デザインスタイル分類:</strong><br>
                        AI判定: {design_result}<br>
                        DB登録値: {sel_b['DESIGN_STYLE']}<br><br>
                        <strong>訴求タイプ分類:</strong><br>
                        AI判定: {appeal_result}<br>
                        DB登録値: {sel_b['APPEAL_TYPE']}<br><br>
                        <strong>構成要素検出 (multi):</strong><br>
                        {elements_result}
                    </div>""", unsafe_allow_html=True)

        # ③ AI_EXTRACT — テキスト抽出
        with col_btn3:
            if st.button("📝 テキスト抽出 (EXTRACT)", key="btn_img_extract"):
                with st.spinner("AI_EXTRACT でバナー内テキストを抽出中..."):
                    ext_res = run_query(f"""
                        SELECT AI_EXTRACT(
                            file => TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{sel_b["IMAGE_PATH"]}'),
                            responseFormat => {{
                                'headline': 'メインの見出しテキスト',
                                'sub_copy': 'サブコピーやキャッチコピー',
                                'cta_text': 'CTAボタンのテキスト',
                                'game_title': 'ゲームタイトル名',
                                'badge_text': 'バッジやラベルのテキスト',
                                'brand_text': 'ブランド名やサービス名'
                            }}
                        ) AS extraction
                    """)
                    extraction = ext_res.iloc[0]["EXTRACTION"]
                    try:
                        ext_data = json.loads(extraction)
                        if "response" in ext_data:
                            ext_data = ext_data["response"]
                        # テーブル形式で表示
                        st.markdown(f"""<div class="ai-response">
                            <div class="ai-label">📝 AI_EXTRACT — テキスト抽出結果</div>
                        </div>""", unsafe_allow_html=True)
                        ext_rows = []
                        labels = {
                            "headline": "見出し", "sub_copy": "サブコピー",
                            "cta_text": "CTAテキスト", "game_title": "ゲームタイトル",
                            "badge_text": "バッジ/ラベル", "brand_text": "ブランド名"
                        }
                        for key, label in labels.items():
                            ai_val = ext_data.get(key, "—")
                            ext_rows.append({"抽出項目": label, "AI抽出結果": ai_val})
                        st.dataframe(pd.DataFrame(ext_rows), use_container_width=True)

                        # DB値との比較
                        st.markdown("**DB登録値との比較:**")
                        compare_rows = [
                            {"項目": "見出し", "AI抽出": ext_data.get("headline", "—"), "DB値": sel_b["HEADLINE_TEXT"]},
                            {"項目": "CTA", "AI抽出": ext_data.get("cta_text", "—"), "DB値": sel_b["CTA_TEXT"]},
                        ]
                        st.dataframe(pd.DataFrame(compare_rows), use_container_width=True)
                    except Exception:
                        st.markdown(f"""<div class="ai-response">
                            <div class="ai-label">📝 AI_EXTRACT — テキスト抽出結果</div>
                            {str(extraction).replace(chr(10), "<br>")}
                        </div>""", unsafe_allow_html=True)
    else:
        st.info("バナー画像が見つかりません。setup/06_banner_stage_setup.sql を実行してください。")


# ====================================================================
# TAB 4: AI自然言語分析
# ====================================================================
with tab4:
    st.subheader("🤖 Cortex AI — 自然言語でデータを分析")
    st.caption("SNOWFLAKE.CORTEX.COMPLETE関数を使用。ゲームKPIデータをコンテキストに含め、自然言語の質問に回答します。")

    # サンプル質問
    sample_questions = [
        "直近3ヶ月でARPPUが最も高いゲームタイトルは何ですか？",
        "刀剣乱舞ONLINEとコードギアスのDAUを比較して、どちらが成長傾向にありますか？",
        "課金率が最も高いジャンルはどれですか？その要因は何だと思いますか？",
        "バナー広告でCTRが最も高いデザインスタイルと訴求タイプの組み合わせは？",
        "ユーザーレビューの評価が高いゲームの特徴をデータから分析してください。",
    ]

    st.markdown("**サンプル質問:**")
    selected_sample = st.selectbox("質問を選択（またはカスタム入力）", ["カスタム入力"] + sample_questions)
    if selected_sample == "カスタム入力":
        question = st.text_area("質問を入力してください", height=80,
            placeholder="例: 先月DAUが最も増加したゲームはどれですか？その増加率は？")
    else:
        question = selected_sample
        st.text_area("選択した質問", value=question, height=80, disabled=True)

    if st.button("🤖 AIに質問する", key="btn_ai_ask") and question:
        with st.spinner("Snowflake Cortex AI が分析中..."):
            # コンテキストデータを取得
            context_df = run_query("""
                SELECT
                    g.GAME_NAME,
                    ROUND(AVG(m.DAU))              AS avg_dau,
                    ROUND(AVG(m.MAU))              AS avg_mau,
                    ROUND(SUM(m.REVENUE)/1e6, 1)  AS revenue_m,
                    ROUND(AVG(m.ARPU), 1)         AS avg_arpu,
                    ROUND(AVG(m.ARPPU), 1)        AS avg_arppu,
                    ROUND(AVG(m.PAYING_USERS)*100.0/NULLIF(AVG(m.DAU),0), 2) AS pay_rate_pct,
                    ROUND(AVG(rev.RATING), 2)     AS avg_rating
                FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
                JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID = g.GAME_ID
                LEFT JOIN (
                    SELECT GAME_ID, AVG(RATING) AS RATING
                    FROM EXNOA_DEMO.DMM_GAMES.USER_REVIEWS
                    GROUP BY GAME_ID
                ) rev ON g.GAME_ID = rev.GAME_ID
                WHERE m.METRIC_DATE >= DATEADD('month', -3, (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
                GROUP BY g.GAME_NAME
                ORDER BY revenue_m DESC
            """)
            context_str = context_df.to_string(index=False)

            # 広告データも追加
            ad_context = run_query("""
                SELECT
                    b.DESIGN_STYLE, b.APPEAL_TYPE, b.CREATIVE_TYPE,
                    ROUND(AVG(d.CTR)*100, 4) AS avg_ctr_pct,
                    ROUND(AVG(d.CVR)*100, 4) AS avg_cvr_pct
                FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS b
                JOIN EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d ON b.BANNER_ID = d.BANNER_ID
                GROUP BY 1,2,3
                ORDER BY avg_ctr_pct DESC
            """).to_string(index=False)

            full_prompt = f"""あなたはゲームプラットフォーム事業の経営戦略コンサルタントです。DMM GAMES（合同会社EXNOA運営）のデータを分析し、経営会議・戦略会議で使えるレベルの回答を生成してください。

【ゲームKPIデータ（直近3ヶ月平均）】
カラム: GAME_NAME / avg_dau / avg_mau / revenue_m(百万円) / avg_arpu / avg_arppu / pay_rate_pct(課金率%) / avg_rating(5段階)
{context_str}

【広告バナーパフォーマンスデータ】
{ad_context}

【質問】
{question}

【回答フレームワーク — 必ず以下の5段階構造で回答してください】

■ Step 1: データファクト
- 質問に直接回答するデータポイントを具体的な数値とともに提示
- 関連する比較軸（タイトル間・期間比較・ジャンル比較）があれば併記

■ Step 2: 要因仮説
- そのデータが示す結果の背景にある要因を、ユーザー行動・市場動向・タイトル特性の3軸で仮説立て
- 相関関係と因果関係を区別して記述

■ Step 3: 業界ベンチマーク比較
- 日本のモバイル/PCゲーム市場の一般的なKPI水準との比較
  (参考: 一般的なDAU/MAU比率=15-25%、PUR=2-5%、ARPU=¥30-80、ARPPU=¥800-2500)
- DMM GAMESの強み・弱みがどこにあるかを客観的に評価

■ Step 4: 戦略提言
- 短期施策（1-3ヶ月で実行可能）と中長期施策（6ヶ月以上）を分けて提案
- 各施策に期待されるKPIインパクトを定量的に推定
- 投資対効果（ROI）の観点で優先順位づけ

■ Step 5: モニタリング指標
- 施策実行後に追跡すべき先行指標・遅行指標を各2-3個提示
- アラート閾値（いつ施策を見直すべきか）の目安"""

            ai_result = run_query(f"""
                SELECT SNOWFLAKE.CORTEX.COMPLETE(
                    'claude-4-sonnet',
                    '{full_prompt.replace("'", "''")}'
                ) AS answer
            """)
            answer = ai_result.iloc[0]["ANSWER"]
            try:
                answer = json.loads(answer)["choices"][0]["messages"]
            except Exception:
                pass

            st.markdown(f"""<div class="ai-response">
                <div class="ai-label">✨ Cortex COMPLETE (claude-4-sonnet)</div>
                {answer.replace(chr(10), "<br>")}
            </div>""", unsafe_allow_html=True)

            # 関連データも表示
            with st.expander("📊 参照データを表示"):
                st.dataframe(context_df, use_container_width=True)


# ====================================================================
# TAB 5: DMM GAMES AIアシスタント (Cortex Agent)
# ====================================================================
with tab5:
    st.subheader("💬 DMM GAMES AIアシスタント")
    st.markdown("""
    <div style="background:#0f2744;border:1px solid #3b82f6;border-radius:10px;padding:16px;margin-bottom:16px;">
    <strong style="color:#38bdf8">🚀 Snowflake Intelligence × Cortex Agent</strong><br>
    <span style="color:#94a3b8;font-size:0.9rem">
    このアシスタントは <strong>Cortex Analyst</strong>（構造化KPIデータ）と
    <strong>Cortex Search</strong>（社内PDFドキュメント）を自動的に組み合わせ、
    数値と定性情報を統合した深いインサイトを提供します。
    </span>
    </div>
    """, unsafe_allow_html=True)

    # チャット履歴の初期化
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # サンプル質問
    col_q1, col_q2 = st.columns(2)
    sample_q = [
        "刀剣乱舞のDAUが先月比で変化した理由を教えて",
        "ARPPUが最も高いタイトルとその戦略的背景は？",
        "DMM GAMESのマーケティング戦略2025の重点施策は？",
        "コードギアスの2周年キャンペーンの効果はどうだった？",
    ]
    with col_q1:
        if st.button(f"💬 {sample_q[0]}", key="sq1", use_container_width=True):
            st.session_state.pending_question = sample_q[0]
        if st.button(f"💬 {sample_q[2]}", key="sq3", use_container_width=True):
            st.session_state.pending_question = sample_q[2]
    with col_q2:
        if st.button(f"💬 {sample_q[1]}", key="sq2", use_container_width=True):
            st.session_state.pending_question = sample_q[1]
        if st.button(f"💬 {sample_q[3]}", key="sq4", use_container_width=True):
            st.session_state.pending_question = sample_q[3]

    # チャット履歴表示
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"""<div class="chat-user">👤 {msg["content"]}</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="chat-ai">
                <div class="ai-label">🤖 DMM GAMES AI</div>
                {msg["content"].replace(chr(10), "<br>")}
            </div>""", unsafe_allow_html=True)

    # 入力
    user_input = st.text_input("メッセージを入力", key="chat_input",
        placeholder="例: 直近でDAUが最も増加したタイトルは？その背景にある戦略は？")

    # ペンディング質問の処理
    if "pending_question" in st.session_state:
        user_input = st.session_state.pending_question
        del st.session_state.pending_question

    if st.button("送信 ➤", key="btn_send") and user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        with st.spinner("🔍 Cortex Analyst + Cortex Search で分析中..."):
            try:
                # Cortex Agent REST API を呼び出す
                snowflake_host = session.get_current_account().lower().replace("_", "-")
                api_url = f"https://{snowflake_host}.snowflakecomputing.com/api/v2/cortex/agents:run"
                token = session.connection.rest.token
                payload = {
                    "model": "claude-4-sonnet",
                    "agent": "EXNOA_DEMO.AGENTS.DMM_GAMES_AI_AGENT",
                    "messages": [{"role": "user", "content": [{"type": "text", "text": user_input}]}],
                    "stream": False
                }
                headers = {
                    "Authorization": f"Snowflake Token=\"{token}\"",
                    "Content-Type": "application/json"
                }
                resp = requests.post(api_url, json=payload, headers=headers, timeout=60)
                if resp.status_code == 200:
                    resp_json = resp.json()
                    # レスポンスからメッセージを取り出す
                    answer = ""
                    for choice in resp_json.get("choices", []):
                        msg_content = choice.get("message", {}).get("content", [])
                        for c in msg_content:
                            if isinstance(c, dict) and c.get("type") == "text":
                                answer += c.get("text", "")
                            elif isinstance(c, str):
                                answer += c
                    if not answer:
                        answer = str(resp_json)
                else:
                    # フォールバック: COMPLETE関数で対応
                    raise Exception(f"API error {resp.status_code}")

            except Exception as e:
                # フォールバック: COMPLETE関数でKPIデータを使って回答
                ctx = run_query("""
                    SELECT g.GAME_NAME,
                        ROUND(AVG(m.DAU)) avg_dau,
                        ROUND(SUM(m.REVENUE)/1e6,1) rev_m,
                        ROUND(AVG(m.ARPPU)) avg_arppu
                    FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
                    JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID=g.GAME_ID
                    WHERE m.METRIC_DATE >= DATEADD('month',-3,(SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
                    GROUP BY g.GAME_NAME ORDER BY rev_m DESC
                """).to_string(index=False)

                fb_prompt = f"""あなたはDMM GAMES（合同会社EXNOA運営）プラットフォーム専属の経営戦略AIアドバイザーです。
ゲームプラットフォーム運営・デジタルエンタメ事業の深い知見を持ち、データドリブンな戦略提言を行います。

【直近3ヶ月 タイトル別KPIサマリ】
カラム: GAME_NAME / avg_dau / rev_m(百万円) / avg_arppu
{ctx}

【質問】
{user_input}

【回答ガイドライン】
1. まずデータから読み取れる事実を具体的数値とともに端的に述べる
2. その背景にある要因仮説をユーザー行動・市場環境・タイトル特性の観点で分析
3. 業界ベンチマーク（日本ゲーム市場のDAU/MAU比率15-25%、PUR2-5%、ARPPU ¥800-2500等）と比較して強み・課題を指摘
4. 実行可能なアクションプランを優先度付きで提案（短期1-3ヶ月 / 中長期6ヶ月+）
5. 各提案の期待KPIインパクトを定量的に推定

※ 注意: Cortex Agentが利用できなかったため、限定的なKPIデータでの回答です。より詳細な分析にはKPIダッシュボード（Tab1）やゲーム分析（Tab2）もご活用ください。"""
                fb_res = run_query(f"""
                    SELECT SNOWFLAKE.CORTEX.COMPLETE(
                        'claude-4-sonnet',
                        '{fb_prompt.replace("'","''")}'
                    ) AS a
                """)
                raw = fb_res.iloc[0]["A"]
                try:
                    answer = json.loads(raw)["choices"][0]["messages"]
                except Exception:
                    answer = raw

        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.button("🗑 会話をリセット", key="btn_clear"):
        st.session_state.chat_history = []
        st.rerun()
