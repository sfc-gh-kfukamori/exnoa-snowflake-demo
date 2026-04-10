-- ============================================================
-- EXNOA / DMM GAMES Snowflake Demo - Database Setup
-- 合同会社EXNOA (DMM GAMES) デモ用データベースセットアップ
-- ============================================================

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;

-- ============================================================
-- 1. DATABASE AND SCHEMAS
-- ============================================================

CREATE OR REPLACE DATABASE EXNOA_DEMO
  COMMENT = 'DMM GAMES / EXNOA Snowflakeデモ用データベース';

CREATE OR REPLACE SCHEMA EXNOA_DEMO.DMM_GAMES
  COMMENT = 'DMM GAMESプラットフォームの構造化データ（KPI・広告・レビュー）';

CREATE OR REPLACE SCHEMA EXNOA_DEMO.KNOWLEDGE
  COMMENT = 'EXNOAナレッジドキュメント（PDFチャンク・Cortex Search用）';

CREATE OR REPLACE SCHEMA EXNOA_DEMO.AGENTS
  COMMENT = 'Semantic View / Cortex Agent 定義スキーマ';

-- ============================================================
-- 2. STAGES
-- ============================================================

CREATE OR REPLACE STAGE EXNOA_DEMO.DMM_GAMES.STREAMLIT_STAGE
  COMMENT = 'Streamlit in Snowflake アプリファイル用ステージ';

CREATE OR REPLACE STAGE EXNOA_DEMO.KNOWLEDGE.DOCUMENTS_STAGE
  COMMENT = 'EXNOAナレッジPDFドキュメント用ステージ';

-- ============================================================
-- 3. TABLE DEFINITIONS
-- ============================================================

USE DATABASE EXNOA_DEMO;
USE SCHEMA DMM_GAMES;

-- 3.1 ゲームタイトルマスタ
CREATE OR REPLACE TABLE GAME_TITLES (
  GAME_ID         NUMBER AUTOINCREMENT PRIMARY KEY,
  GAME_NAME       VARCHAR(200)  NOT NULL,
  GENRE           VARCHAR(50)   COMMENT 'ゲームジャンル',
  PLATFORM        VARCHAR(80)   COMMENT '対応プラットフォーム',
  RELEASE_DATE    DATE          COMMENT 'サービス開始日',
  PUBLISHER_TYPE  VARCHAR(50)   COMMENT '自社パブリッシング / 他社提供',
  DEVELOPER       VARCHAR(200)  COMMENT '開発会社',
  STATUS          VARCHAR(20)   DEFAULT 'ACTIVE',
  DESCRIPTION     VARCHAR(2000) COMMENT 'タイトル概要',
  THUMBNAIL_COLOR VARCHAR(10)   COMMENT 'UIカラー用HEXコード'
);

-- 3.2 日次KPIメトリクス
CREATE OR REPLACE TABLE DAILY_METRICS (
  METRIC_ID     NUMBER AUTOINCREMENT PRIMARY KEY,
  GAME_ID       NUMBER        NOT NULL,
  METRIC_DATE   DATE          NOT NULL,
  DAU           NUMBER        COMMENT '日次アクティブユーザー数',
  MAU           NUMBER        COMMENT '月次アクティブユーザー数',
  NEW_USERS     NUMBER        COMMENT '新規ユーザー数',
  CHURNED_USERS NUMBER        COMMENT '離脱ユーザー数',
  PAYING_USERS  NUMBER        COMMENT '課金ユーザー数',
  REVENUE       NUMBER(12,2)  COMMENT '日次売上（円）',
  ARPU          NUMBER(10,2)  COMMENT 'Average Revenue Per User（円）',
  ARPPU         NUMBER(10,2)  COMMENT 'Average Revenue Per Paid User（円）',
  FOREIGN KEY (GAME_ID) REFERENCES GAME_TITLES(GAME_ID)
);

-- 3.3 広告キャンペーン
CREATE OR REPLACE TABLE AD_CAMPAIGNS (
  CAMPAIGN_ID   NUMBER AUTOINCREMENT PRIMARY KEY,
  CAMPAIGN_NAME VARCHAR(200),
  GAME_ID       NUMBER,
  START_DATE    DATE,
  END_DATE      DATE,
  BUDGET        NUMBER(12,2)  COMMENT '予算（円）',
  CAMPAIGN_TYPE VARCHAR(50)   COMMENT '新規獲得 / リテンション / ブランド認知',
  CHANNEL       VARCHAR(100)  COMMENT '広告媒体',
  STATUS        VARCHAR(20),
  FOREIGN KEY (GAME_ID) REFERENCES GAME_TITLES(GAME_ID)
);

-- 3.4 バナー広告クリエイティブ
CREATE OR REPLACE TABLE AD_BANNERS (
  BANNER_ID     NUMBER AUTOINCREMENT PRIMARY KEY,
  CAMPAIGN_ID   NUMBER,
  BANNER_NAME   VARCHAR(200),
  BANNER_SIZE   VARCHAR(20)   COMMENT '300x250 / 728x90 / 320x50',
  CREATIVE_TYPE VARCHAR(50)   COMMENT 'アニメーション / 静止画',
  HEADLINE_TEXT VARCHAR(500)  COMMENT '見出しコピー',
  BODY_TEXT     VARCHAR(1000) COMMENT '本文コピー',
  CTA_TEXT      VARCHAR(100)  COMMENT 'CTAボタンテキスト',
  DESIGN_STYLE  VARCHAR(50)   COMMENT 'キャラクター訴求 / イベント訴求 / 報酬訴求',
  APPEAL_TYPE   VARCHAR(50)   COMMENT '感情訴求 / 機能訴求 / 希少性訴求',
  CREATED_AT    TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
  FOREIGN KEY (CAMPAIGN_ID) REFERENCES AD_CAMPAIGNS(CAMPAIGN_ID)
);

-- 3.5 バナー配信実績
CREATE OR REPLACE TABLE BANNER_DELIVERY (
  DELIVERY_ID   NUMBER AUTOINCREMENT PRIMARY KEY,
  BANNER_ID     NUMBER,
  DELIVERY_DATE DATE,
  IMPRESSIONS   NUMBER,
  CLICKS        NUMBER,
  CONVERSIONS   NUMBER,
  SPEND         NUMBER(10,2)  COMMENT '費用（円）',
  CTR           NUMBER(7,5)   COMMENT 'Click Through Rate',
  CVR           NUMBER(7,5)   COMMENT 'Conversion Rate',
  CPA           NUMBER(10,2)  COMMENT 'Cost Per Acquisition（円）',
  FOREIGN KEY (BANNER_ID) REFERENCES AD_BANNERS(BANNER_ID)
);

-- 3.6 ユーザーレビュー
CREATE OR REPLACE TABLE USER_REVIEWS (
  REVIEW_ID     NUMBER AUTOINCREMENT PRIMARY KEY,
  GAME_ID       NUMBER,
  REVIEW_DATE   DATE,
  RATING        NUMBER(2,1)   COMMENT '評価（1.0〜5.0）',
  REVIEW_TEXT   VARCHAR(2000) COMMENT 'レビュー本文',
  PLATFORM      VARCHAR(20)   COMMENT 'PC / スマートフォン',
  HELPFUL_COUNT NUMBER        DEFAULT 0 COMMENT '参考になった数',
  FOREIGN KEY (GAME_ID) REFERENCES GAME_TITLES(GAME_ID)
);

-- 3.7 プラットフォーム月次サマリ
CREATE OR REPLACE TABLE PLATFORM_MONTHLY_SUMMARY (
  SUMMARY_ID      NUMBER AUTOINCREMENT PRIMARY KEY,
  SUMMARY_MONTH   VARCHAR(7)    COMMENT 'YYYY-MM形式',
  TOTAL_MAU       NUMBER        COMMENT '全タイトル合計MAU',
  TOTAL_REVENUE   NUMBER(14,2)  COMMENT '全タイトル合計売上（円）',
  TOTAL_NEW_USERS NUMBER        COMMENT '全タイトル合計新規ユーザー',
  AVG_GAMES_PER_USER NUMBER(4,2) COMMENT '1人あたり平均プレイ本数',
  PAYING_RATE     NUMBER(5,4)   COMMENT 'プラットフォーム全体課金率',
  PLATFORM_ARPU   NUMBER(8,2)   COMMENT 'プラットフォーム全体ARPU'
);

-- ============================================================
-- 4. GAME TITLES DATA
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.GAME_TITLES
  (GAME_NAME, GENRE, PLATFORM, RELEASE_DATE, PUBLISHER_TYPE, DEVELOPER, STATUS, DESCRIPTION, THUMBNAIL_COLOR)
VALUES
  ('刀剣乱舞ONLINE', 'RPG', 'PC / スマートフォン', '2015-01-14',
   '自社パブリッシング', 'EXNOA LLC / ニトロプラス', 'ACTIVE',
   '日本刀を擬人化した「刀剣男士」たちを育成・収集するブラウザゲーム。歴史上の名刀が個性豊かなキャラクターとして登場し、女性ユーザーを中心に絶大な人気を誇る。2015年のサービス開始以来、ミュージカル・舞台など多彩なメディアミックスを展開。ARPPUが特に高く、イベント期間中の課金率上昇が顕著。',
   '#E8B4A0'),

  ('艦隊これくしょん -艦これ-', 'シミュレーション', 'PC', '2013-04-23',
   '自社パブリッシング', 'DMM.com POWERCHORD STUDIO / C2プレパラート', 'ACTIVE',
   '艦艇を美少女キャラクターに擬人化した艦隊育成シミュレーション。2013年のサービス開始時に社会現象を起こしたDMM GAMESの草分け的タイトル。根強いファンに支えられ長期運営を継続。二次創作文化との共存で独自のエコシステムを確立しており、ユーザーの平均継続年数が非常に長い。',
   '#4A7FA5'),

  ('神姫PROJECT', 'RPG', 'PC / スマートフォン', '2016-03-30',
   '自社パブリッシング', 'EXNOA LLC / テクロス', 'ACTIVE',
   '神話・伝承をベースにした美少女キャラクター「神姫」を育成するRPG。高品質な3Dグラフィックと戦略性の高いバトルシステムが特徴。ガチャによるキャラクター収集要素も充実し、プラットフォーム内でも課金率・ARPPUが上位の主力タイトル。定期的な神姫追加で新鮮さを維持。',
   '#8B5CF6'),

  ('御城プロジェクト:RE〜CASTLE DEFENSE〜', 'タワーディフェンス', 'PC / スマートフォン', '2014-11-11',
   '自社パブリッシング', 'DMM GAMES', 'ACTIVE',
   '日本各地の名城を擬人化した「城娘」たちで敵の侵略を防ぐタワーディフェンスゲーム。城の歴史的背景を活かしたストーリーと個性豊かな城娘キャラクターが人気。定期的なイベントで既存ユーザーの継続率が高く、安定した月次売上を維持している息の長いタイトル。',
   '#059669'),

  ('FLOWER KNIGHT GIRL', 'RPG', 'PC / スマートフォン', '2015-01-27',
   '自社パブリッシング', 'EXNOA LLC', 'ACTIVE',
   '花を擬人化した「花騎士」が悪の害虫と戦う美少女RPG。豊富なキャラクター数と充実したストーリーが特徴。累計1000万ダウンロードを超える長期運営タイトル。定期的なガチャ更新とコラボイベントで安定した売上を維持。ユーザーのゲーム内滞在時間が長くエンゲージメントが高い。',
   '#F59E0B'),

  ('千年戦争アイギス', 'タワーディフェンス', 'PC / スマートフォン', '2014-08-05',
   '自社パブリッシング', 'EXNOA LLC', 'ACTIVE',
   '中世ファンタジー世界を舞台にしたタワーディフェンスRPG。戦略性の高いゲームシステムとキャラクターの個性が熱狂的なファンを獲得。コアユーザー向けの高難易度コンテンツと定期的なアップデートで長期的な支持を維持。DAUは少ないがARPPUが高くLTVの非常に高いユーザーを多数抱える。',
   '#DC2626'),

  ('コードギアス 反逆のルルーシュ ロストストーリーズ', 'RPG', 'PC / スマートフォン', '2022-05-17',
   '他社提供', 'f4samurai', 'ACTIVE',
   '人気アニメ「コードギアス」を原作としたRPG。原作キャラクターに加え新規オリジナルキャラクターも多数登場。アニメIPの強力なブランド力を活かし、既存ファンと新規ユーザー双方へのアプローチを実現。大型コラボイベント開催時にDAUが顕著に上昇する特性を持つ新進タイトル。',
   '#1D4ED8'),

  ('文豪とアルケミスト', 'RPG', 'PC / スマートフォン', '2016-11-01',
   '自社パブリッシング', 'EXNOA LLC', 'ACTIVE',
   '太宰治・芥川龍之介など実在の文豪たちを擬人化した育成RPG。日本を代表する文豪キャラクターが登場し、文学ファン・女性ユーザーから高い支持を集める。舞台・ミュージカル化もされており、DMM GAMESでは珍しい女性ユーザー比率の高いタイトル。コンテンツ完成度への評価が特に高い。',
   '#7C3AED');

-- ============================================================
-- 5. DAILY METRICS (18ヶ月: 2023-07-01 ~ 2024-12-31)
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
  (GAME_ID, METRIC_DATE, DAU, MAU, NEW_USERS, CHURNED_USERS, PAYING_USERS, REVENUE, ARPU, ARPPU)
WITH date_series AS (
  SELECT DATEADD('day', SEQ4(), '2023-07-01')::DATE AS d
  FROM TABLE(GENERATOR(ROWCOUNT => 550))
  WHERE DATEADD('day', SEQ4(), '2023-07-01') <= '2024-12-31'
),
game_params AS (
  -- game_id, base_dau, base_mau, base_new, base_churn, pay_rate, base_arppu, is_declining
  SELECT 1 gid, 148000 bdau, 642000 bmau, 2750 bnew, 2600 bchurn, 0.0385 pr, 1220.0 barppu, FALSE AS decl
  UNION ALL SELECT 2, 78000, 342000, 1180, 1100, 0.0275, 1360.0, TRUE
  UNION ALL SELECT 3, 64000, 278000, 1820, 1720, 0.0525, 1255.0, FALSE
  UNION ALL SELECT 4, 44000, 196000, 880,  840,  0.0355, 1145.0, FALSE
  UNION ALL SELECT 5, 29500, 132000, 590,  555,  0.0315, 905.0,  TRUE
  UNION ALL SELECT 6, 24500, 108000, 490,  475,  0.0445, 1255.0, FALSE
  UNION ALL SELECT 7, 98000, 425000, 3480, 3150, 0.0482, 1215.0, FALSE
  UNION ALL SELECT 8, 69000, 302000, 1380, 1280, 0.0412, 1025.0, FALSE
),
raw AS (
  SELECT
    gp.gid AS game_id,
    ds.d   AS metric_date,
    GREATEST(500, ROUND(
      gp.bdau
      * (1 + 0.13 * IFF(DAYOFWEEK(ds.d) IN (1, 7), 1, 0))
      * (1 + 0.22 * IFF(UNIFORM(0::FLOAT, 1::FLOAT, RANDOM()) > 0.87, 1, 0))
      * (1 + 0.07 * SIN(2 * 3.14159265 * DATEDIFF('day', '2023-07-01', ds.d) / 365.25))
      * IFF(gp.decl, GREATEST(0.80, 1 - 0.0018 * DATEDIFF('month', '2023-07-01', ds.d)), 1.0)
      * (1 + UNIFORM(-0.04::FLOAT, 0.04::FLOAT, RANDOM()))
    )) AS dau,
    GREATEST(1000, ROUND(
      gp.bmau * (1 + 0.05 * SIN(2 * 3.14159265 * DATEDIFF('day', '2023-07-01', ds.d) / 365.25))
    )) AS mau,
    GREATEST(0, ROUND(gp.bnew  * (1 + UNIFORM(-0.25::FLOAT, 0.35::FLOAT, RANDOM())))) AS new_users,
    GREATEST(0, ROUND(gp.bchurn * (1 + UNIFORM(-0.20::FLOAT, 0.20::FLOAT, RANDOM())))) AS churned_users,
    gp.pr    AS pay_rate,
    gp.barppu AS base_arppu
  FROM date_series ds
  CROSS JOIN game_params gp
),
with_paying AS (
  SELECT *,
    GREATEST(1, ROUND(dau * pay_rate * (1 + UNIFORM(-0.08::FLOAT, 0.12::FLOAT, RANDOM())))) AS paying_users
  FROM raw
),
with_revenue AS (
  SELECT *,
    GREATEST(0, ROUND(
      paying_users * base_arppu * (1 + UNIFORM(-0.18::FLOAT, 0.28::FLOAT, RANDOM())),
      2
    )) AS revenue
  FROM with_paying
)
SELECT
  game_id,
  metric_date,
  dau,
  mau,
  new_users,
  churned_users,
  paying_users,
  revenue,
  ROUND(revenue / NULLIF(dau, 0), 2)          AS arpu,
  ROUND(revenue / NULLIF(paying_users, 0), 2) AS arppu
FROM with_revenue;

-- ============================================================
-- 6. AD CAMPAIGNS
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.AD_CAMPAIGNS
  (CAMPAIGN_NAME, GAME_ID, START_DATE, END_DATE, BUDGET, CAMPAIGN_TYPE, CHANNEL, STATUS)
VALUES
-- 刀剣乱舞ONLINE
('刀剣乱舞 夏イベント新規獲得2024', 1, '2024-07-01', '2024-07-31', 8000000, '新規獲得', 'Twitter/X・YouTube', 'COMPLETED'),
('刀剣乱舞 周年記念リテンション', 1, '2024-01-10', '2024-01-31', 5000000, 'リテンション', 'DMM GAMES内', 'COMPLETED'),
('刀剣乱舞 秋冬ブランド認知', 1, '2024-10-01', '2024-11-30', 12000000, 'ブランド認知', 'YouTube・ニコニコ動画', 'ACTIVE'),
-- 艦これ
('艦これ 新規艦娘追加キャンペーン', 2, '2024-08-15', '2024-09-15', 3000000, '新規獲得', 'Twitter/X', 'COMPLETED'),
('艦これ 冬イベント告知', 2, '2024-11-01', '2024-12-25', 4500000, 'リテンション', 'Twitter/X・公式サイト', 'ACTIVE'),
-- 神姫PROJECT
('神姫PROJECT 新神姫実装キャンペーン', 3, '2024-09-01', '2024-09-30', 6000000, '新規獲得', 'Twitter/X・DMM GAMES内', 'COMPLETED'),
('神姫PROJECT ハロウィンイベント', 3, '2024-10-15', '2024-10-31', 3500000, 'リテンション', 'Twitter/X', 'COMPLETED'),
-- 御城プロジェクト
('御城プロジェクト 歴史コラボ', 4, '2024-08-01', '2024-09-30', 4000000, '新規獲得', '歴史系メディア・Twitter/X', 'COMPLETED'),
-- コードギアス ロストストーリーズ
('コードギアス 2周年記念大型', 7, '2024-05-17', '2024-06-17', 15000000, 'ブランド認知', 'YouTube・Twitter/X・交通広告', 'COMPLETED'),
('コードギアス 新章開幕キャンペーン', 7, '2024-10-01', '2024-11-30', 10000000, '新規獲得', 'YouTube・Twitter/X', 'ACTIVE'),
-- 文豪とアルケミスト
('文アル 新文豪実装キャンペーン', 8, '2024-07-15', '2024-08-15', 3000000, 'リテンション', 'Twitter/X・Tumblr', 'COMPLETED'),
('文アル ステージイベント連動', 8, '2024-09-01', '2024-10-31', 5000000, 'ブランド認知', 'Twitter/X・舞台メディア', 'COMPLETED');

-- ============================================================
-- 7. AD BANNERS
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.AD_BANNERS
  (CAMPAIGN_ID, BANNER_NAME, BANNER_SIZE, CREATIVE_TYPE, HEADLINE_TEXT, BODY_TEXT, CTA_TEXT, DESIGN_STYLE, APPEAL_TYPE)
VALUES
-- キャンペーン1: 刀剣乱舞 夏イベント新規獲得
(1, '刀剣乱舞_夏イベント_300x250_キャラ', '300x250', '静止画',
 '【期間限定】夏イベント開催中！新刀剣男士が登場',
 '人気刀剣男士が新衣装で登場！今だけの特別なイベントをお見逃しなく。無料で今すぐ始められます。',
 '今すぐ無料プレイ', 'キャラクター訴求', '希少性訴求'),
(1, '刀剣乱舞_夏イベント_728x90_報酬', '728x90', 'アニメーション',
 '夏イベント参加で★5刀剣男士確定GET！',
 '期間限定イベントで強力な刀剣男士をゲットしよう',
 'イベントに参加する', 'イベント訴求', '感情訴求'),
(1, '刀剣乱舞_夏_320x50_スマホ', '320x50', '静止画',
 '刀剣乱舞ONLINE 夏の陣開幕',
 '無料で今すぐ始めよう',
 '無料プレイ', 'キャラクター訴求', '感情訴求'),

-- キャンペーン2: 刀剣乱舞 周年記念
(2, '刀剣乱舞_9周年_300x250_感謝', '300x250', 'アニメーション',
 '刀剣乱舞ONLINE 9周年ありがとうキャンペーン！',
 '9年間の感謝を込めて豪華ログインボーナス実施中。復帰プレイヤーも大歓迎！',
 '9周年キャンペーンを確認', 'イベント訴求', '感情訴求'),
(2, '刀剣乱舞_9周年_728x90_復帰', '728x90', '静止画',
 '久しぶりでも安心！9周年復帰キャンペーン開催中',
 '復帰者向け特別アイテムプレゼント実施中',
 '復帰する', 'イベント訴求', '感情訴求'),

-- キャンペーン5: 艦これ 冬イベント
(5, '艦これ_冬イベント_300x250_新艦娘', '300x250', '静止画',
 '【艦これ】冬イベント2024 甲作戦司令部',
 '新艦娘多数実装！今冬も激戦の海域が待っている。',
 '出撃する', 'イベント訴求', '希少性訴求'),
(5, '艦これ_冬イベント_728x90', '728x90', 'アニメーション',
 '艦これ冬イベ2024 E-5新艦娘「矢矧改二」実装',
 '期間限定の海域に挑め！',
 '今すぐ出撃', 'キャラクター訴求', '希少性訴求'),

-- キャンペーン6: 神姫PROJECT
(6, '神姫_新神姫_300x250_3D', '300x250', 'アニメーション',
 '【新実装】SSR神姫「ティアマト」降臨！',
 '最高レアリティのSSR神姫が新登場。高解像度3Dビジュアルとアクションバトルを体験せよ。',
 '神姫を召喚する', 'キャラクター訴求', '希少性訴求'),
(6, '神姫_新神姫_728x90', '728x90', '静止画',
 '神姫PROJECT 新SSR神姫実装！召喚確率UP中',
 '期間限定ピックアップガチャ開催中',
 'ガチャを引く', 'キャラクター訴求', '希少性訴求'),
(6, '神姫_新規_300x250_機能', '300x250', '静止画',
 'DMM GAMESの人気RPG 神姫PROJECT',
 '3Dビジュアル×戦略バトル。あなただけのパーティを作ろう。',
 '無料で始める', '機能訴求', '機能訴求'),

-- キャンペーン9: コードギアス 2周年
(9, 'コードギアス_2周年_300x250_ルルーシュ', '300x250', 'アニメーション',
 '【コードギアス ロストストーリーズ】2周年記念！ルルーシュが帰ってくる',
 '2周年記念大型アップデート実施！新章「ゼロの帰還」が開幕。SSR確定スカウト券プレゼント中。',
 '2周年キャンペーンを確認', 'キャラクター訴求', '感情訴求'),
(9, 'コードギアス_2周年_728x90', '728x90', 'アニメーション',
 '2周年SSR確定！ルルーシュ・スザクが揃う今がチャンス',
 '期間限定SSR確定スカウト実施中',
 'スカウトする', 'キャラクター訴求', '希少性訴求'),
(9, 'コードギアス_2周年_320x50', '320x50', '静止画',
 'コードギアス ロストストーリーズ 2周年',
 '今すぐ参加',
 '参加する', 'イベント訴求', '感情訴求'),

-- キャンペーン10: コードギアス 新章
(10, 'コードギアス_新章_300x250_新キャラ', '300x250', 'アニメーション',
 '新章開幕！オリジナルキャラクター「エリア11の亡命者」登場',
 'コードギアスの新たな物語が始まる。オリジナルストーリーと豪華声優陣が贈る感動の新章。',
 '新章を体験する', 'キャラクター訴求', '感情訴求'),
(10, 'コードギアス_新章_728x90', '728x90', '静止画',
 '新章開幕 新規SSRキャラ実装！ピックアップガチャ開催',
 '新キャラクターをゲットするチャンス',
 'ガチャを引く', 'キャラクター訴求', '希少性訴求'),

-- キャンペーン11: 文アル
(11, '文アル_新文豪_300x250', '300x250', '静止画',
 '【文豪とアルケミスト】新文豪「北原白秋」実装！',
 '詩人・北原白秋が文アルに登場。新たな文豪の物語をお楽しみください。',
 '白秋を迎える', 'キャラクター訴求', '感情訴求'),
(11, '文アル_新文豪_728x90', '728x90', '静止画',
 '文アル 新文豪「北原白秋」ピックアップガチャ開催',
 '期間限定確率アップ中',
 'ガチャを確認', 'キャラクター訴求', '希少性訴求');

-- ============================================================
-- 8. BANNER DELIVERY DATA (過去90日)
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY
  (BANNER_ID, DELIVERY_DATE, IMPRESSIONS, CLICKS, CONVERSIONS, SPEND, CTR, CVR, CPA)
WITH banner_list AS (
  SELECT BANNER_ID,
    CASE DESIGN_STYLE
      WHEN 'キャラクター訴求' THEN 0.0142
      WHEN 'イベント訴求'     THEN 0.0128
      WHEN '報酬訴求'         THEN 0.0118
      ELSE 0.0115
    END AS base_ctr,
    CASE APPEAL_TYPE
      WHEN '希少性訴求' THEN 0.048
      WHEN '感情訴求'   THEN 0.042
      WHEN '機能訴求'   THEN 0.035
      ELSE 0.038
    END AS base_cvr,
    CASE CREATIVE_TYPE
      WHEN 'アニメーション' THEN 85000
      ELSE 65000
    END AS base_imp
  FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS
),
date_range AS (
  SELECT DATEADD('day', SEQ4(), '2024-07-01')::DATE AS d
  FROM TABLE(GENERATOR(ROWCOUNT => 185))
  WHERE DATEADD('day', SEQ4(), '2024-07-01') <= '2024-12-31'
)
SELECT
  bl.banner_id,
  dr.d AS delivery_date,
  ROUND(bl.base_imp * (1 + UNIFORM(-0.30::FLOAT, 0.40::FLOAT, RANDOM()))) AS impressions,
  0 AS clicks_placeholder,
  0 AS conversions_placeholder,
  0 AS spend_placeholder,
  ROUND(bl.base_ctr * (1 + UNIFORM(-0.20::FLOAT, 0.30::FLOAT, RANDOM())), 5) AS ctr,
  ROUND(bl.base_cvr * (1 + UNIFORM(-0.25::FLOAT, 0.25::FLOAT, RANDOM())), 5) AS cvr,
  0 AS cpa_placeholder
FROM banner_list bl
CROSS JOIN date_range dr;

-- クリック数・CV数・費用・CPAを更新
UPDATE EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY SET
  CLICKS      = GREATEST(0, ROUND(IMPRESSIONS * CTR)),
  CONVERSIONS = GREATEST(0, ROUND(IMPRESSIONS * CTR * CVR)),
  SPEND       = GREATEST(0, ROUND(IMPRESSIONS * 0.8 * (1 + UNIFORM(-0.15::FLOAT, 0.15::FLOAT, RANDOM())), 2));

UPDATE EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY SET
  CPA = IFF(CONVERSIONS > 0, ROUND(SPEND / CONVERSIONS, 2), 99999);

-- ============================================================
-- 9. USER REVIEWS
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.USER_REVIEWS
  (GAME_ID, REVIEW_DATE, RATING, REVIEW_TEXT, PLATFORM, HELPFUL_COUNT)
VALUES
-- 刀剣乱舞ONLINE (game_id=1)
(1, '2024-09-15', 5.0, '9年以上プレイし続けているのですが、今でも新しい刀剣男士が実装されるたびにワクワクします。ストーリーの深さと各キャラクターの個性が素晴らしく、ファンアートやグッズ展開も充実していて、ゲームを超えたコンテンツとして楽しめています。課金もしていますが、その価値は十分にあると思います。', 'PC', 245),
(1, '2024-08-20', 4.5, '刀剣乱舞のイベントは本当に作り込まれていて毎回楽しみにしています。ただ、最近はイベントの頻度が上がってきて少し追いつくのが大変になってきました。もう少しのんびりプレイできる環境があると嬉しいです。それ以外は文句なしの満足度です。', 'スマートフォン', 128),
(1, '2024-07-10', 3.5, 'キャラクターのデザインや世界観は好きなのですが、ゲームシステムが少し古く感じることがあります。UIの改善やモバイル対応の強化をしてほしいです。長期運営タイトルとしての宿命かもしれませんが、もう少し現代的なUXになってくれると嬉しいです。', 'スマートフォン', 89),
(1, '2024-11-05', 5.0, '舞台とゲームを並行して楽しんでいます。DMM GAMESでのゲーム体験が、リアルなイベントへの興味にもつながっていて、コンテンツの広がりに感動しています。10周年に向けてさらに盛り上がることを期待しています！', 'PC', 312),

-- 艦隊これくしょん (game_id=2)
(2, '2024-10-20', 4.0, '10年以上の長期運営タイトルとして、安定したクオリティを保ち続けているのは素晴らしいと思います。冬イベントも毎年楽しみにしています。最近はUI改善も進んでいて、昔より遊びやすくなりました。', 'PC', 178),
(2, '2024-09-05', 3.0, 'イベントの難易度が年々上がっている気がして、社会人プレイヤーにはつらい部分があります。もう少しカジュアルにプレイできる選択肢があると嬉しいです。ゲーム自体は好きなので続けていきたいです。', 'PC', 95),
(2, '2024-11-25', 4.5, '艦これは単なるゲームを超えた存在になっていると思います。コミュニティの温かさや、長年積み上げられたコンテンツの深さが他には替えられない価値を持っています。これからも末長く続いてほしいです。', 'PC', 203),

-- 神姫PROJECT (game_id=3)
(3, '2024-10-01', 4.5, '3Dグラフィックのクオリティが特に素晴らしいです。新しい神姫が実装されるたびにモーションやボイスの完成度に驚かされます。ガチャの確率も最近改善されて課金しやすくなりました。バトルの戦略性も高くやりごたえがあります。', 'PC', 167),
(3, '2024-08-15', 3.5, 'ゲーム自体は面白いのですが、ガチャの費用対効果が少し気になります。好きな神姫を確実に入手するのが難しく、気づくと大きな金額を使っていることがあります。天井システムの改善を希望します。', 'スマートフォン', 142),
(3, '2024-11-10', 5.0, '神姫PROJECTは本当によくできたゲームです。毎月新しいコンテンツが追加されて飽きません。サポートの対応も丁寧で、ユーザーのことを考えた運営姿勢が伝わってきます。長年プレイして後悔していません。', 'PC', 289),

-- 御城プロジェクト (game_id=4)
(4, '2024-09-20', 4.0, '日本の城への興味がこのゲームを通じて深まりました。各城娘のデザインが城の特徴をうまく表現していて、実際に城を訪れたくなります。タワーディフェンスとしてのゲームバランスも良好で長く楽しんでいます。', 'PC', 134),
(4, '2024-08-05', 4.5, '定期的なイベントが充実していて、のんびりプレイしながらも常に新しい楽しみがあります。課金要素はありますが、無課金でも十分楽しめるバランスが保たれているのが好印象です。運営の方針に信頼感があります。', 'スマートフォン', 198),

-- コードギアス (game_id=7)
(7, '2024-06-01', 5.0, '原作アニメの大ファンとして非常に満足しています。ルルーシュはじめ原作キャラクターの声優さんが全員参加していて、ゲームオリジナルストーリーも原作の雰囲気をしっかり継承しています。2周年でさらに盛り上がっていて最高です！', 'スマートフォン', 356),
(7, '2024-07-20', 4.0, 'IPゲームとしてのクオリティは高いと思います。新キャラクターの追加も積極的で、飽きさせない工夫がされています。ただ、ストーリーをもう少しゆっくりのペースで楽しみたいという気持ちはあります。', 'スマートフォン', 124),
(7, '2024-10-15', 3.5, 'コードギアスファンとして始めましたが、ガチャゲーとしての側面が強く、好きなキャラを入手するためのコストが高めです。無課金だと少しつらい場面もありますが、ストーリーは本当に良いのでやめられません。', 'スマートフォン', 87),

-- 文豪とアルケミスト (game_id=8)
(8, '2024-08-30', 5.0, '日本文学の世界観を活かした素晴らしいゲームです。各文豪のキャラクター設定が丁寧で、ゲームを通じて実際の文豪作品に興味を持つきっかけになりました。声優さんの演技も素晴らしく、毎回ストーリーで感動しています。', 'PC', 278),
(8, '2024-09-25', 4.5, '文アルは他のDMM GAMESのタイトルとは少し違う、文化的な深みがあるゲームだと思います。舞台化もされていてゲーム外でも楽しめます。コアユーザーとして長く支持していきたいです。', 'PC', 195),

-- FLOWER KNIGHT GIRL (game_id=5)
(5, '2024-07-15', 4.0, '花騎士は長くプレイしていますが、キャラクターの数が非常に多くコレクション要素が充実しています。定期的なガチャ更新とイベントで飽きずに続けられています。スマホ対応も改善されて遊びやすくなりました。', 'スマートフォン', 143),

-- 千年戦争アイギス (game_id=6)
(6, '2024-10-05', 5.0, 'アイギスは高難易度コンテンツが充実していて、クリアできたときの達成感が半端ないです。課金額は多めですが、コンテンツの質と量を考えると満足しています。長期運営でも常にアップデートが続いている運営姿勢を評価しています。', 'PC', 312);

-- ============================================================
-- 10. PLATFORM MONTHLY SUMMARY
-- ============================================================

INSERT INTO EXNOA_DEMO.DMM_GAMES.PLATFORM_MONTHLY_SUMMARY
  (SUMMARY_MONTH, TOTAL_MAU, TOTAL_REVENUE, TOTAL_NEW_USERS, AVG_GAMES_PER_USER, PAYING_RATE, PLATFORM_ARPU)
WITH monthly AS (
  SELECT
    TO_VARCHAR(DATE_TRUNC('month', METRIC_DATE), 'YYYY-MM') AS mo,
    SUM(MAU) / COUNT(DISTINCT GAME_ID)                      AS avg_mau,
    SUM(REVENUE)                                            AS total_rev,
    SUM(NEW_USERS)                                          AS total_new,
    SUM(PAYING_USERS)                                       AS total_paying,
    SUM(DAU)                                                AS total_dau
  FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
  GROUP BY 1
)
SELECT
  mo,
  ROUND(avg_mau),
  ROUND(total_rev, 2),
  total_new,
  ROUND(3.8 + UNIFORM(-0.3::FLOAT, 0.5::FLOAT, RANDOM()), 2) AS avg_games,
  ROUND(total_paying / NULLIF(total_dau, 0), 4),
  ROUND(total_rev / NULLIF(total_dau, 0), 2)
FROM monthly
ORDER BY mo;

-- ============================================================
-- 11. VERIFICATION
-- ============================================================

SELECT 'GAME_TITLES'          AS tbl, COUNT(*) AS rows FROM EXNOA_DEMO.DMM_GAMES.GAME_TITLES
UNION ALL
SELECT 'DAILY_METRICS',                COUNT(*)        FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS
UNION ALL
SELECT 'AD_CAMPAIGNS',                 COUNT(*)        FROM EXNOA_DEMO.DMM_GAMES.AD_CAMPAIGNS
UNION ALL
SELECT 'AD_BANNERS',                   COUNT(*)        FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS
UNION ALL
SELECT 'BANNER_DELIVERY',              COUNT(*)        FROM EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY
UNION ALL
SELECT 'USER_REVIEWS',                 COUNT(*)        FROM EXNOA_DEMO.DMM_GAMES.USER_REVIEWS
UNION ALL
SELECT 'PLATFORM_MONTHLY_SUMMARY',     COUNT(*)        FROM EXNOA_DEMO.DMM_GAMES.PLATFORM_MONTHLY_SUMMARY
ORDER BY tbl;
