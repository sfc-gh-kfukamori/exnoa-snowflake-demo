# DMM GAMES Intelligence Hub — Snowflake Demo

**合同会社EXNOA（DMM GAMES運営）向け Snowflake デモプロジェクト**

Streamlit in Snowflake (SiS) と Snowflake Cortex AI を組み合わせた、ゲームプラットフォームのデータ分析・AI インサイト統合ダッシュボードです。

---

## アーキテクチャ

```
┌─────────────────────────────────────────────────────────────────────┐
│                  Streamlit in Snowflake (SiS)                       │
│                  dmm_games_analytics.py                              │
│                                                                     │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐ ┌────────────┐  │
│  │ Tab 1   │ │ Tab 2   │ │ Tab 3   │ │  Tab 4   │ │   Tab 5    │  │
│  │ KPI     │ │ タイトル │ │ バナー  │ │ AI自然   │ │ AIアシス   │  │
│  │ ダッシュ │ │ 分析    │ │ 広告    │ │ 言語分析 │ │ タント     │  │
│  │ボード   │ │         │ │ 分析    │ │          │ │            │  │
│  │         │ │SENTIMENT│ │COMPLETE │ │ COMPLETE │ │Agent API   │  │
│  │ SQL集計 │ │+COMPLETE│ │+AI画像  │ │(RAG)     │ │+COMPLETE   │  │
│  └─────────┘ └─────────┘ └─────────┘ └──────────┘ └────────────┘  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
┌───────────────────┐ ┌────────────────┐ ┌────────────────────┐
│  Cortex AI        │ │ Semantic View  │ │ Cortex Search      │
│  Functions        │ │ (Cortex       │ │ Service            │
│                   │ │  Analyst)      │ │                    │
│  SENTIMENT()      │ │ GAME_KPI_      │ │ EXNOA_KNOWLEDGE_   │
│  COMPLETE()       │ │ ANALYTICS      │ │ SEARCH             │
│                   │ │                │ │                    │
│  claude-4-sonnet  │ │ 6テーブル      │ │ 17チャンク(PDF)    │
└───────────────────┘ └────────────────┘ └────────────────────┘
```

### 使用 Snowflake サービス

| サービス | 用途 | 利用箇所 |
|---------|------|---------|
| `SNOWFLAKE.CORTEX.SENTIMENT()` | テキスト感情スコア (-1.0〜+1.0) | Tab 2 レビュー分析 |
| `SNOWFLAKE.CORTEX.COMPLETE()` | LLM プロンプト → 自然言語回答生成 | Tab 2, 3, 4, 5 |
| `SNOWFLAKE.CORTEX.AI_COMPLETE()` | マルチモーダル画像分析（TO_FILE連携） | Tab 3 バナー画像AI分析 |
| `SNOWFLAKE.CORTEX.AI_CLASSIFY()` | 画像カテゴリ分類（単一/マルチ） | Tab 3 バナー画像AI分析 |
| `SNOWFLAKE.CORTEX.AI_EXTRACT()` | 画像からの構造化データ抽出 | Tab 3 バナー画像AI分析 |
| `TO_FILE()` | ステージ上のファイル参照 | Tab 3 AI画像関数の入力 |
| Cortex Agent REST API | Analyst + Search の統合呼び出し | Tab 5 メイン経路 |
| Semantic View (Cortex Analyst) | 自然言語 → SQL 変換の意味モデル | Tab 5 Agent 経由 |
| Cortex Search Service | PDF 文書のセマンティック検索 | Tab 5 Agent 経由 |

---

## データモデル

```
┌────────────────────┐         ┌─────────────────────┐
│   USER_REVIEWS     │         │   AD_CAMPAIGNS      │
│                    │         │                     │
│ PK REVIEW_ID       │         │ PK CAMPAIGN_ID      │
│ FK GAME_ID ────────┤    ┌────┤ FK GAME_ID          │
│    REVIEW_DATE     │    │    │    CAMPAIGN_NAME     │
│    RATING          │    │    │    START_DATE        │
│    REVIEW_TEXT     │    │    │    END_DATE          │
│    PLATFORM        │    │    │    BUDGET            │
│    HELPFUL_COUNT   │    │    │    CAMPAIGN_TYPE     │
└────────────────────┘    │    │    CHANNEL           │
                          │    │    STATUS            │
┌────────────────────┐    │    └──────────┬──────────┘
│   GAME_TITLES      │    │               │
│   (マスタ)         │    │               │ CAMPAIGN_ID
│                    │    │               │
│ PK GAME_ID ────────┼────┘    ┌──────────▼──────────┐
│    GAME_NAME       │         │   AD_BANNERS        │
│    GENRE           │         │                     │
│    PLATFORM        │         │ PK BANNER_ID        │
│    RELEASE_DATE    │         │ FK CAMPAIGN_ID      │
│    PUBLISHER_TYPE  │         │    BANNER_NAME      │
│    DEVELOPER       │         │    BANNER_SIZE      │
│    STATUS          │         │    CREATIVE_TYPE    │
└────────┬───────────┘         │    HEADLINE_TEXT    │
         │                     │    DESIGN_STYLE     │
         │ GAME_ID             │    APPEAL_TYPE      │
         │                     └──────────┬──────────┘
┌────────▼───────────┐                    │
│   DAILY_METRICS    │                    │ BANNER_ID
│                    │                    │
│ PK METRIC_ID       │         ┌──────────▼──────────┐
│ FK GAME_ID         │         │   BANNER_DELIVERY   │
│    METRIC_DATE     │         │                     │
│    DAU / MAU       │         │ PK DELIVERY_ID      │
│    NEW_USERS       │         │ FK BANNER_ID        │
│    CHURNED_USERS   │         │    DELIVERY_DATE    │
│    PAYING_USERS    │         │    IMPRESSIONS      │
│    REVENUE         │         │    CLICKS           │
│    ARPU / ARPPU    │         │    CONVERSIONS      │
└────────────────────┘         │    SPEND            │
                               │    CTR / CVR / CPA  │
                               └─────────────────────┘
```

### テーブル関係

| 親テーブル | 子テーブル | FK | 関係 |
|-----------|-----------|-----|------|
| GAME_TITLES | DAILY_METRICS | GAME_ID | 1 : N（タイトルごとの日次KPI） |
| GAME_TITLES | USER_REVIEWS | GAME_ID | 1 : N（タイトルごとのレビュー） |
| GAME_TITLES | AD_CAMPAIGNS | GAME_ID | 1 : N（タイトルごとのキャンペーン） |
| AD_CAMPAIGNS | AD_BANNERS | CAMPAIGN_ID | 1 : N（キャンペーンごとのバナー） |
| AD_BANNERS | BANNER_DELIVERY | BANNER_ID | 1 : N（バナーごとの配信実績） |

### データ規模

| テーブル | 行数 | 期間 |
|---------|------|------|
| GAME_TITLES | 8 | — |
| DAILY_METRICS | 4,400 | 2023-07-01 〜 2024-12-31 |
| USER_REVIEWS | タイトルごと複数 | — |
| AD_CAMPAIGNS | 複数 | — |
| AD_BANNERS | 複数 | — |
| BANNER_DELIVERY | 複数 | — |

---

## セットアップ手順

### 前提条件

- Snowflake アカウント（AWS AP-NORTHEAST-1 / Tokyo リージョン推奨）
- `ACCOUNTADMIN` ロール
- Python 3.8+ （PDF 生成スクリプト用）
- `reportlab` パッケージ（`pip install reportlab`）
- Noto Sans JP フォント（`NotoSansJP-Regular.otf`, `NotoSansJP-Bold.otf`）をプロジェクトルートに配置

### Step 1: データベース・テーブル・ダミーデータ作成

```sql
-- Snowflake Worksheet または SnowSQL で実行
-- setup/01_database_setup.sql
```

以下を作成します:
- データベース `EXNOA_DEMO`（3スキーマ: `DMM_GAMES`, `KNOWLEDGE`, `AGENTS`）
- 6テーブル + ダミーデータの INSERT

### Step 2: PDF 文書生成

```bash
python setup/02_generate_pdfs.py
```

Cortex Search 用の PDF 文書（5ファイル）を `pdfs/` ディレクトリに生成します:
- `exnoa_annual_report_2024.pdf` — 事業報告書
- `dmm_games_marketing_strategy_2025.pdf` — マーケティング戦略
- `touken_ranbu_title_report.pdf` — 刀剣乱舞 タイトルレポート
- `kancolle_operation_report.pdf` — 艦これ 運営レポート
- `exnoa_ai_data_strategy_2025.pdf` — AI・データ戦略

### Step 3: Cortex Search サービス作成

```sql
-- setup/03_knowledge_setup.sql
```

以下を実行します:
1. PDF をステージにアップロード
2. Cortex Search Service `EXNOA_KNOWLEDGE_SEARCH` を作成

### Step 4: Semantic View + Cortex Agent 作成

```sql
-- setup/04_cortex_setup.sql
```

以下を作成します:
1. Semantic View `GAME_KPI_ANALYTICS`（6テーブル / 18ファクト / 19ディメンション / 17メトリクス）
2. Cortex Agent `DMM_GAMES_AI_AGENT`（Analyst + Search 統合）

### Step 5: バナー画像生成 + ステージセットアップ

```bash
# バナー画像生成（Pillow 必要: pip install Pillow）
python setup/05_generate_banners.py
```

17 枚のダミーバナー画像を `banners/` ディレクトリに生成します。

```sql
-- setup/06_banner_stage_setup.sql
-- BANNER_IMAGES_STAGE 作成 + IMAGE_PATH カラム追加
-- 実行後、バナー画像をアップロード:
PUT file://banners/*.png @EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
ALTER STAGE EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE REFRESH;
```

### Step 6: Streamlit アプリのデプロイ

```sql
-- Snowflake Worksheet で実行
CREATE OR REPLACE STREAMLIT EXNOA_DEMO.DMM_GAMES.DMM_GAMES_ANALYTICS
  ROOT_LOCATION = '@EXNOA_DEMO.DMM_GAMES.STREAMLIT_STAGE/dmm_games_analytics'
  MAIN_FILE = 'dmm_games_analytics.py'
  QUERY_WAREHOUSE = 'COMPUTE_WH'
  TITLE = 'DMM GAMES Intelligence Hub';

-- ファイルアップロード
PUT file://streamlit/dmm_games_analytics.py @EXNOA_DEMO.DMM_GAMES.STREAMLIT_STAGE/dmm_games_analytics/ OVERWRITE=TRUE AUTO_COMPRESS=FALSE;
PUT file://streamlit/environment.yml @EXNOA_DEMO.DMM_GAMES.STREAMLIT_STAGE/dmm_games_analytics/ OVERWRITE=TRUE AUTO_COMPRESS=FALSE;
```

---

## 各タブの機能と AI ロジック

### Tab 1: プラットフォーム KPI ダッシュボード

SQL 集計のみ（AI 不使用）。直近 3 ヶ月の KPI カード + 4 つのチャート:
- 月次売上推移（タイトル別エリアチャート）
- ジャンル別売上比率（円グラフ）
- DAU/MAU 月次推移（折れ線グラフ）
- ARPPU 推移（タイトル別折れ線）

### Tab 2: ゲームタイトル分析 — レビュー感情分析

**Cortex 機能**: `SENTIMENT()` + `COMPLETE()`

```
ボタンクリック
  → SENTIMENT(): 各レビューに感情スコア (-1.0〜+1.0) を付与
  → COMPLETE(): レビュー全文をプロンプトに含め、戦略的分析レポートを生成
```

プロンプト設計（5段階フレームワーク）:
1. **総合評価サマリー** — NPS 推定、感情クラスター分析
2. **ユーザーセグメント別インサイト** — ヘビー / ライト / 新規の 3 軸
3. **競合・市場文脈での位置づけ** — 差別化ポイント
4. **戦略的アクション提案（3つ）** — KPI インパクト・実行難易度付き
5. **リスクアラート** — 離脱加速の兆候

### Tab 3: バナー広告分析 — AI 改善提案 + 画像 AI 分析

**Cortex 機能**: `COMPLETE()` + `AI_COMPLETE()` + `AI_CLASSIFY()` + `AI_EXTRACT()` + `TO_FILE()`

#### バナー広告 AI 改善提案

```
ボタンクリック
  → CTR 最低 vs 最高バナーを特定（SQL 集計）
  → COMPLETE(): 比較データ + ペルソナ情報 → 改善提案を生成
```

プロンプト設計（4段階フレームワーク）:
1. **低パフォーマンスの根本原因分析** — コピー・デザイン・訴求軸のギャップ
2. **改善案 3 案** — 見出しコピー / CTA / デザイン方向性 / 想定 CTR 改善率
3. **AB テスト設計案** — テスト変数・サンプルサイズ・判定基準
4. **クリエイティブ運用の中長期提言** — ローテーション戦略

#### バナー画像 AI 分析（TO_FILE × Cortex AI Functions）

ステージ上のバナー画像ファイルに対して 3 種類の AI 関数を実行:

```
バナー選択
  → [AI_COMPLETE] マルチモーダル画像分析（デザイン評価・改善提案）
  → [AI_CLASSIFY] デザインカテゴリ分類（単一 + マルチラベル）
  → [AI_EXTRACT] 構造化メタデータ抽出（見出し・CTA・ゲーム名等）
```

```sql
-- AI_COMPLETE: マルチモーダル画像分析（3引数形式）
SELECT AI_COMPLETE('claude-4-sonnet', '{prompt}',
    TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{image_path}')) AS analysis

-- AI_CLASSIFY: デザインカテゴリ分類
SELECT AI_CLASSIFY(
    TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{image_path}'),
    ['キャラクター訴求', 'イベント訴求', '機能訴求', '報酬訴求']) AS design_class

-- AI_CLASSIFY: マルチラベル要素検出
SELECT AI_CLASSIFY(
    TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{image_path}'),
    ['キャラクターイラスト', 'テキスト見出し', 'CTAボタン', 'ロゴ', '背景グラデーション', 'イベントバッジ'],
    {'output_mode': 'multi'}) AS elements

-- AI_EXTRACT: 構造化データ抽出
SELECT AI_EXTRACT(
    file => TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', '{image_path}'),
    responseFormat => {'headline': '...', 'cta_text': '...', 'game_title': '...'}) AS extraction
```

> **技術ポイント**: `TO_FILE()` は Snowflake ステージ上のファイルを AI 関数に渡すための関数。`AI_COMPLETE` は 3 引数形式（モデル, プロンプト, TO_FILE）でマルチモーダル入力を受け付ける。`AI_CLASSIFY` / `AI_EXTRACT` は第一引数に `TO_FILE()` を直接渡す。

### Tab 4: AI 自然言語分析 — RAG パターン

**Cortex 機能**: `COMPLETE()`

```
ユーザーが自然言語で質問
  → SQL 集計: タイトル別 KPI + 広告バナーデータをコンテキストとして取得
  → COMPLETE(): コンテキスト + 質問 → 5 段階フレームワークで回答
```

プロンプト設計（5段階フレームワーク）:
1. **データファクト** — 数値引用、比較軸の併記
2. **要因仮説** — ユーザー行動・市場動向・タイトル特性の 3 軸
3. **業界ベンチマーク比較** — DAU/MAU 比率、PUR、ARPPU 等
4. **戦略提言** — 短期 (1-3ヶ月) / 中長期 (6ヶ月+)、ROI 優先順位
5. **モニタリング指標** — 先行 / 遅行指標、アラート閾値

> **技術ポイント**: LLM は Snowflake に直接アクセスしない。SQL 集計結果を `.to_string()` でテキスト化し、プロンプトに埋め込む「RAG (Retrieval-Augmented Generation)」パターン。

### Tab 5: DMM GAMES AI アシスタント — Cortex Agent

**Cortex 機能**: Cortex Agent REST API → フォールバック: `COMPLETE()`

```
ユーザーがチャットで質問
  → [メイン] POST /api/v2/cortex/agents:run
     → Agent が自動判断:
        KPI 質問 → Cortex Analyst (Semantic View → SQL 生成)
        文書質問 → Cortex Search (PDF セマンティック検索)
        複合質問 → 両ツール併用
  → [フォールバック] Agent 失敗時 → COMPLETE() で KPI データベースの回答
```

Agent の認証には SiS セッションのトークン (`session.connection.rest.token`) を流用。

---

## Cortex Agent の内部構造

### Agent 構成

```json
{
  "models": {"orchestration": "auto"},
  "tools": [
    {"tool_spec": {"type": "cortex_analyst_text_to_sql", "name": "GameKPIAnalyst"}},
    {"tool_spec": {"type": "cortex_search", "name": "EXNOAKnowledgeSearch"}}
  ],
  "tool_resources": {
    "GameKPIAnalyst": {"semantic_view": "EXNOA_DEMO.AGENTS.GAME_KPI_ANALYTICS"},
    "EXNOAKnowledgeSearch": {"search_service": "EXNOA_DEMO.KNOWLEDGE.EXNOA_KNOWLEDGE_SEARCH"}
  }
}
```

### Semantic View

Cortex Analyst が自然言語を SQL に変換するための「意味辞書」。全カラムに日本語 synonyms を定義:

| セクション | 件数 | 例 |
|-----------|------|-----|
| tables | 6 | synonyms: 'ゲームタイトル', '日次KPI', 'バナー広告' |
| facts | 18 | DAU synonyms: '日次アクティブユーザー', REVENUE synonyms: '売上' |
| dimensions | 19 | GAME_NAME synonyms: 'ゲーム名', METRIC_DATE synonyms: '計測日' |
| metrics | 17 | SUM(REVENUE) synonyms: '合計売上', AVG(ARPU) synonyms: '平均ARPU' |

### Cortex Search Service

PDF 文書をチャンク分割 → ベクトル埋め込み → セマンティック類似度検索:
- ソース: 5 つの PDF（事業報告書、マーケ戦略、タイトルレポート、AI 戦略）
- 17 チャンクとしてインデックス化

---

## 技術的な注意点

### COMPLETE 関数 (V6)

```sql
-- 2 引数のみ (モデル名, プロンプト)
SELECT SNOWFLAKE.CORTEX.COMPLETE('claude-4-sonnet', '{prompt}') AS answer

-- NG: 3 引数はエラー
SELECT SNOWFLAKE.CORTEX.COMPLETE('claude-4-sonnet', '{prompt}', {'max_tokens': 4096})
```

### シングルクォートのエスケープ

```python
prompt.replace("'", "''")  # SQL 内のシングルクォートを二重に
```

### 日付範囲の処理

ダミーデータの最終日が `2024-12-31` のため、`CURRENT_DATE()` ではなく `MAX(METRIC_DATE)` を基準にする:

```sql
-- NG
WHERE METRIC_DATE >= DATEADD('month', -3, CURRENT_DATE())

-- OK
WHERE METRIC_DATE >= DATEADD('month', -3,
    (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
```

### COMPLETE レスポンスのパース

```python
raw = result.iloc[0]["ANSWER"]
try:
    answer = json.loads(raw)["choices"][0]["messages"]  # JSON 形式
except Exception:
    answer = raw  # プレーンテキスト
```

### SiS の Streamlit バージョン制約

- Streamlit 1.41.0（`st.dataframe()` に `hide_index` パラメータ非対応）
- `requests` ライブラリは `environment.yml` に明記が必要

### Semantic View DDL 構文

- テーブルに `as ALIAS` は使えない（テーブル名がそのまま暗黙のエイリアス）
- `facts` / `dimensions` のエイリアスは実際のカラム名と一致させる
- 日本語は `synonyms` と `comment` にのみ使用（エイリアスは ASCII）
- セクション順序は固定: `tables` → `facts` → `dimensions` → `metrics`

---

## ファイル構成

```
exnoa-snowflake-demo/
├── README.md                      # 本ドキュメント
├── .gitignore
├── setup/
│   ├── 01_database_setup.sql      # DB・テーブル・ダミーデータ作成
│   ├── 02_generate_pdfs.py        # Cortex Search 用 PDF 生成スクリプト
│   ├── 03_knowledge_setup.sql     # Cortex Search Service 作成
│   ├── 04_cortex_setup.sql        # Semantic View + Agent DDL
│   ├── 05_generate_banners.py     # ダミーバナー画像生成スクリプト (Pillow)
│   └── 06_banner_stage_setup.sql  # バナーステージ作成 + IMAGE_PATH 設定
├── streamlit/
│   ├── dmm_games_analytics.py     # メイン SiS アプリ (5タブ)
│   └── environment.yml            # Python 依存関係
├── generate_pptx.py               # AI 機能解説 PowerPoint 生成スクリプト
└── AI機能ロジック解説.md            # AI 機能ロジック解説 (テキスト版)
```

---

## Snowflake オブジェクト一覧

| オブジェクト | 種別 | 場所 |
|------------|------|------|
| `EXNOA_DEMO` | Database | — |
| `DMM_GAMES` | Schema | EXNOA_DEMO |
| `KNOWLEDGE` | Schema | EXNOA_DEMO |
| `AGENTS` | Schema | EXNOA_DEMO |
| `GAME_TITLES` | Table | DMM_GAMES |
| `DAILY_METRICS` | Table | DMM_GAMES |
| `AD_CAMPAIGNS` | Table | DMM_GAMES |
| `AD_BANNERS` | Table | DMM_GAMES |
| `BANNER_DELIVERY` | Table | DMM_GAMES |
| `USER_REVIEWS` | Table | DMM_GAMES |
| `STREAMLIT_STAGE` | Stage | DMM_GAMES |
| `BANNER_IMAGES_STAGE` | Stage (DIRECTORY) | DMM_GAMES |
| `DMM_GAMES_ANALYTICS` | Streamlit App | DMM_GAMES |
| `DOCUMENTS_STAGE` | Stage | KNOWLEDGE |
| `EXNOA_KNOWLEDGE_SEARCH` | Cortex Search | KNOWLEDGE |
| `GAME_KPI_ANALYTICS` | Semantic View | AGENTS |
| `DMM_GAMES_AI_AGENT` | Agent | AGENTS |
