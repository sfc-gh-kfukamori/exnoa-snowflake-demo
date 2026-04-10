-- ============================================================
-- EXNOA / DMM GAMES Snowflake Demo - Cortex Setup
-- Semantic View + Cortex Agent 作成
-- ============================================================

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;
USE DATABASE EXNOA_DEMO;
USE SCHEMA AGENTS;

-- ============================================================
-- 1. SEMANTIC VIEW (Cortex Analyst 用)
-- ============================================================

CREATE OR REPLACE SEMANTIC VIEW EXNOA_DEMO.AGENTS.GAME_KPI_ANALYTICS
  tables (
    EXNOA_DEMO.DMM_GAMES.GAME_TITLES with synonyms=('ゲームタイトル','タイトルマスタ','ゲーム一覧') comment='ゲームタイトルのマスタテーブル',
    EXNOA_DEMO.DMM_GAMES.DAILY_METRICS with synonyms=('日次KPI','デイリーメトリクス') comment='日次KPIデータ',
    EXNOA_DEMO.DMM_GAMES.AD_CAMPAIGNS with synonyms=('広告キャンペーン','キャンペーン') comment='広告キャンペーンマスタ',
    EXNOA_DEMO.DMM_GAMES.AD_BANNERS with synonyms=('バナー','バナー広告','クリエイティブ') comment='バナークリエイティブマスタ',
    EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY with synonyms=('バナー配信','配信実績') comment='バナー広告の日次配信実績',
    EXNOA_DEMO.DMM_GAMES.USER_REVIEWS with synonyms=('ユーザーレビュー','レビュー','口コミ') comment='ユーザーレビューデータ'
  )
  facts (
    DAILY_METRICS.DAU as DAU with synonyms=('DAU','日次アクティブユーザー') comment='日次アクティブユーザー数',
    DAILY_METRICS.MAU as MAU with synonyms=('MAU','月次アクティブユーザー') comment='月次アクティブユーザー数',
    DAILY_METRICS.NEW_USERS as NEW_USERS with synonyms=('新規ユーザー数','新規登録') comment='新規登録ユーザー数',
    DAILY_METRICS.CHURNED_USERS as CHURNED_USERS with synonyms=('離脱ユーザー数','チャーン') comment='離脱ユーザー数',
    DAILY_METRICS.PAYING_USERS as PAYING_USERS with synonyms=('課金ユーザー数','課金者数') comment='課金ユーザー数',
    DAILY_METRICS.REVENUE as REVENUE with synonyms=('売上','日次売上') comment='日次売上金額（円）',
    DAILY_METRICS.ARPU as ARPU with synonyms=('ARPU','ユーザー単価') comment='Average Revenue Per User（円）',
    DAILY_METRICS.ARPPU as ARPPU with synonyms=('ARPPU','課金単価') comment='Average Revenue Per Paid User（円）',
    BANNER_DELIVERY.IMPRESSIONS as IMPRESSIONS with synonyms=('インプレッション','表示回数') comment='バナー広告の表示回数',
    BANNER_DELIVERY.CLICKS as CLICKS with synonyms=('クリック数') comment='バナー広告のクリック数',
    BANNER_DELIVERY.CONVERSIONS as CONVERSIONS with synonyms=('コンバージョン数','CV数') comment='バナー広告のコンバージョン数',
    BANNER_DELIVERY.SPEND as SPEND with synonyms=('広告費','費用') comment='バナー広告の費用（円）',
    BANNER_DELIVERY.CTR as CTR with synonyms=('クリック率') comment='Click Through Rate',
    BANNER_DELIVERY.CVR as CVR with synonyms=('コンバージョン率') comment='Conversion Rate',
    BANNER_DELIVERY.CPA as CPA with synonyms=('獲得単価') comment='Cost Per Acquisition（円）',
    USER_REVIEWS.RATING as RATING with synonyms=('評価スコア','レーティング') comment='ユーザー評価（1.0〜5.0）',
    USER_REVIEWS.HELPFUL_COUNT as HELPFUL_COUNT with synonyms=('参考になった数') comment='参考になった数',
    AD_CAMPAIGNS.BUDGET as BUDGET with synonyms=('キャンペーン予算','予算') comment='キャンペーン予算（円）'
  )
  dimensions (
    GAME_TITLES.GAME_NAME as GAME_NAME with synonyms=('ゲーム名','タイトル','タイトル名') comment='ゲームタイトル名',
    GAME_TITLES.GENRE as GENRE with synonyms=('ジャンル','ゲームジャンル') comment='ゲームジャンル',
    GAME_TITLES.PLATFORM as PLATFORM with synonyms=('プラットフォーム','対応端末') comment='対応プラットフォーム',
    GAME_TITLES.PUBLISHER_TYPE as PUBLISHER_TYPE with synonyms=('パブリッシャー種別','配信種別') comment='自社パブリッシング / 他社提供',
    GAME_TITLES.STATUS as STATUS with synonyms=('ステータス','サービス状態') comment='サービス状態',
    GAME_TITLES.RELEASE_DATE as RELEASE_DATE with synonyms=('リリース日','サービス開始日') comment='サービス開始日',
    DAILY_METRICS.METRIC_DATE as METRIC_DATE with synonyms=('計測日','日付','KPI日') comment='KPI計測日',
    AD_CAMPAIGNS.CAMPAIGN_NAME as CAMPAIGN_NAME with synonyms=('キャンペーン名','施策名') comment='広告キャンペーン名',
    AD_CAMPAIGNS.CAMPAIGN_TYPE as CAMPAIGN_TYPE with synonyms=('キャンペーン種別','施策種別') comment='キャンペーン種別',
    AD_CAMPAIGNS.CHANNEL as CHANNEL with synonyms=('広告媒体','配信チャネル') comment='配信チャネル',
    AD_CAMPAIGNS.STATUS as STATUS with synonyms=('キャンペーンステータス') comment='キャンペーン状態',
    AD_BANNERS.BANNER_NAME as BANNER_NAME with synonyms=('バナー名','クリエイティブ名') comment='バナー名',
    AD_BANNERS.BANNER_SIZE as BANNER_SIZE with synonyms=('バナーサイズ','広告サイズ') comment='バナーサイズ',
    AD_BANNERS.CREATIVE_TYPE as CREATIVE_TYPE with synonyms=('クリエイティブ種別','広告形式') comment='クリエイティブ種別',
    AD_BANNERS.DESIGN_STYLE as DESIGN_STYLE with synonyms=('デザインスタイル','デザイン') comment='デザインスタイル',
    AD_BANNERS.APPEAL_TYPE as APPEAL_TYPE with synonyms=('訴求タイプ','訴求方法') comment='訴求タイプ',
    BANNER_DELIVERY.DELIVERY_DATE as DELIVERY_DATE with synonyms=('配信日','広告配信日') comment='バナー配信日',
    USER_REVIEWS.PLATFORM as PLATFORM with synonyms=('レビュープラットフォーム','投稿元') comment='レビュー投稿元',
    USER_REVIEWS.REVIEW_DATE as REVIEW_DATE with synonyms=('レビュー日','投稿日') comment='レビュー投稿日'
  )
  metrics (
    DAILY_METRICS.TOTAL_DAU as SUM(DAILY_METRICS.DAU) with synonyms=('合計DAU') comment='合計DAU',
    DAILY_METRICS.AVG_DAU as AVG(DAILY_METRICS.DAU) with synonyms=('平均DAU') comment='平均DAU',
    DAILY_METRICS.AVG_MAU as AVG(DAILY_METRICS.MAU) with synonyms=('平均MAU') comment='平均MAU',
    DAILY_METRICS.TOTAL_REVENUE as SUM(DAILY_METRICS.REVENUE) with synonyms=('合計売上','総売上') comment='合計売上（円）',
    DAILY_METRICS.AVG_ARPU as AVG(DAILY_METRICS.ARPU) with synonyms=('平均ARPU') comment='平均ARPU（円）',
    DAILY_METRICS.AVG_ARPPU as AVG(DAILY_METRICS.ARPPU) with synonyms=('平均ARPPU') comment='平均ARPPU（円）',
    DAILY_METRICS.TOTAL_PAYING as SUM(DAILY_METRICS.PAYING_USERS) with synonyms=('課金ユーザー合計') comment='課金ユーザー総数',
    DAILY_METRICS.TOTAL_NEW_USERS as SUM(DAILY_METRICS.NEW_USERS) with synonyms=('新規ユーザー合計') comment='新規ユーザー総数',
    BANNER_DELIVERY.TOTAL_IMPRESSIONS as SUM(BANNER_DELIVERY.IMPRESSIONS) with synonyms=('合計インプレッション') comment='合計表示回数',
    BANNER_DELIVERY.TOTAL_CLICKS as SUM(BANNER_DELIVERY.CLICKS) with synonyms=('合計クリック') comment='合計クリック数',
    BANNER_DELIVERY.TOTAL_CONVERSIONS as SUM(BANNER_DELIVERY.CONVERSIONS) with synonyms=('合計CV') comment='合計CV数',
    BANNER_DELIVERY.TOTAL_SPEND as SUM(BANNER_DELIVERY.SPEND) with synonyms=('合計広告費') comment='合計広告費（円）',
    BANNER_DELIVERY.AVG_CTR as AVG(BANNER_DELIVERY.CTR) with synonyms=('平均CTR') comment='平均CTR',
    BANNER_DELIVERY.AVG_CVR as AVG(BANNER_DELIVERY.CVR) with synonyms=('平均CVR') comment='平均CVR',
    BANNER_DELIVERY.AVG_CPA as AVG(BANNER_DELIVERY.CPA) with synonyms=('平均CPA') comment='平均CPA（円）',
    USER_REVIEWS.AVG_RATING as AVG(USER_REVIEWS.RATING) with synonyms=('平均評価') comment='平均評価',
    USER_REVIEWS.REVIEW_COUNT as COUNT(USER_REVIEWS.REVIEW_ID) with synonyms=('レビュー件数') comment='レビュー総件数'
  );

-- 確認
SHOW SEMANTIC VIEWS IN SCHEMA EXNOA_DEMO.AGENTS;

-- ============================================================
-- 2. Cortex Agent (Snowflake Intelligence 用)
-- ============================================================

CREATE OR REPLACE AGENT EXNOA_DEMO.AGENTS.DMM_GAMES_AI_AGENT
FROM SPECIFICATION $$
{
  "models": {
    "orchestration": "auto"
  },
  "instructions": {
    "orchestration": "あなたはDMM GAMESのデータアナリストAIアシスタントです。EXNOAのゲームプラットフォームビジネスに精通しており、KPIデータと社内ドキュメントを組み合わせて、プロデューサーやマーケターが意思決定に役立つインサイトを提供します。回答は必ず日本語で、ビジネス上の示唆も含めて答えてください。",
    "response": "回答は日本語で行ってください。数値データを示す際は、具体的な数字とともにビジネス上の解釈や示唆も添えてください。金額は読みやすい単位（万円、億円）で表示してください。",
    "sample_questions": [
      {"question": "ゲームタイトル別の月次売上推移を教えて"},
      {"question": "刀剣乱舞ONLINEのDAUとARPUの傾向は？"},
      {"question": "バナー広告のCTRが高いクリエイティブの特徴は？"},
      {"question": "EXNOAの2025年マーケティング戦略について教えて"},
      {"question": "課金率が高いゲームとその要因を、数値データとドキュメントの両面から分析して"}
    ]
  },
  "tools": [
    {
      "tool_spec": {
        "type": "cortex_analyst_text_to_sql",
        "name": "GameKPIAnalyst",
        "description": "DMM GAMESのゲームKPIデータを分析するツールです。DAU・MAU・売上・課金率・ARPU・ARPPUなどのKPI、広告キャンペーン・バナー配信実績、ユーザーレビュー評価の分析が可能です。"
      }
    },
    {
      "tool_spec": {
        "type": "cortex_search",
        "name": "EXNOAKnowledgeSearch",
        "description": "EXNOAの社内ドキュメント（事業報告書・マーケティング戦略・タイトル分析レポート・AI戦略文書）を検索するツールです。"
      }
    }
  ],
  "tool_resources": {
    "GameKPIAnalyst": {
      "semantic_view": "EXNOA_DEMO.AGENTS.GAME_KPI_ANALYTICS"
    },
    "EXNOAKnowledgeSearch": {
      "search_service": "EXNOA_DEMO.KNOWLEDGE.EXNOA_KNOWLEDGE_SEARCH"
    }
  }
}
$$;

-- 確認
SHOW AGENTS IN SCHEMA EXNOA_DEMO.AGENTS;

-- ============================================================
-- 3. Semantic View 動作テスト
-- ============================================================

-- テスト1: ゲーム別平均DAU TOP5
SELECT
  ゲーム名,
  ROUND(AVG(dm.DAU)) AS 平均DAU,
  ROUND(AVG(dm.ARPU), 2) AS 平均ARPU,
  ROUND(AVG(dm.ARPPU), 2) AS 平均ARPPU
FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS dm
JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES gt ON dm.GAME_ID = gt.GAME_ID
GROUP BY gt.GAME_NAME
ORDER BY 平均DAU DESC
LIMIT 5;

-- テスト2: 月次売上推移（全タイトル合計）
SELECT
  TO_VARCHAR(DATE_TRUNC('month', METRIC_DATE), 'YYYY-MM') AS 月,
  ROUND(SUM(REVENUE) / 1e8, 2)                           AS 合計売上_億円,
  ROUND(AVG(DAU))                                        AS 平均DAU,
  ROUND(AVG(ARPU), 2)                                    AS 平均ARPU
FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
GROUP BY 1
ORDER BY 1;
