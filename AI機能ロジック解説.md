# DMM GAMES Intelligence Hub — AI機能ロジック解説書

## 全体アーキテクチャ

```
┌─────────────────────────────────────────────────────────────────┐
│              Streamlit in Snowflake (SiS)                       │
│              dmm_games_analytics.py (982行)                     │
│                                                                 │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐ ┌─────────────────┐  │
│  │Tab 1 │ │Tab 2 │ │Tab 3 │ │  Tab 4   │ │     Tab 5       │  │
│  │KPI   │ │タイトル│ │バナー│ │AI自然言語│ │AIアシスタント    │  │
│  │ダッシュ│ │分析   │ │広告  │ │  分析   │ │(チャットボット)  │  │
│  └──────┘ └──┬───┘ └──┬───┘ └────┬─────┘ └───────┬─────────┘  │
│              │        │          │                │             │
│         ┌────┴────┐ ┌─┴──┐  ┌───┴───┐    ┌──────┴──────────┐ │
│         │SENTIMENT│ │    │  │       │    │  Cortex Agent    │ │
│         │COMPLETE │ │ C  │  │  C    │    │  REST API        │ │
│         └─────────┘ │ O  │  │  O    │    │  (/api/v2/       │ │
│                     │ M  │  │  M    │    │   cortex/        │ │
│                     │ P  │  │  P    │    │   agents:run)    │ │
│                     │ L  │  │  L    │    └──────┬───────────┘ │
│                     │ E  │  │  E    │           │             │
│                     │ T  │  │  T    │    ┌──────┴──────────┐ │
│                     │ E  │  │  E    │    │ フォールバック:   │ │
│                     └────┘  └──────┘    │ COMPLETE関数     │ │
│                                          └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────────┐
│ Snowflake Cortex│ │  Semantic View  │ │  Cortex Search      │
│ AI Functions    │ │ (Cortex Analyst)│ │  Service            │
│                 │ │                 │ │                     │
│ ・SENTIMENT()   │ │ GAME_KPI_       │ │ EXNOA_KNOWLEDGE_    │
│ ・COMPLETE()    │ │ ANALYTICS       │ │ SEARCH              │
│                 │ │ (6テーブル,      │ │ (17チャンク,         │
│ Model:          │ │  18ファクト,     │ │  PDF文書)           │
│ claude-4-sonnet │ │  19ディメンション,│ │                     │
│                 │ │  17メトリクス)   │ │                     │
└─────────────────┘ └─────────────────┘ └─────────────────────┘
```

---

## Snowflake Cortex AIサービス一覧

| サービス | 用途 | 利用箇所 |
|---------|------|---------|
| `SNOWFLAKE.CORTEX.SENTIMENT()` | テキストの感情スコアを-1.0〜+1.0で返す | Tab 2 レビュー分析 |
| `SNOWFLAKE.CORTEX.COMPLETE()` | LLMにプロンプトを送り自然言語回答を生成 | Tab 2, 3, 4, 5 |
| Cortex Agent REST API | Agent経由でAnalyst+Searchを統合呼出し | Tab 5 (メイン) |
| Semantic View (Cortex Analyst) | 自然言語→SQL変換のための意味モデル | Tab 5 Agent経由 |
| Cortex Search Service | PDF文書のセマンティック検索 | Tab 5 Agent経由 |

---

## Tab別 AI機能詳細

---

### Tab 2: ゲームタイトル分析 — レビュー感情分析

**使用Cortex機能**: `SENTIMENT()` + `COMPLETE()`

#### 処理フロー

```
ユーザーが「AIレビュー分析を実行」ボタンをクリック
        │
        ▼
┌──────────────────────────────────┐
│ Step 1: SENTIMENT() で感情スコア │  ← Cortex AI関数
│ 各レビューに -1.0〜+1.0 を付与   │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ Step 2: COMPLETE() でサマリー生成 │  ← LLM (claude-4-sonnet)
│ レビュー全文をプロンプトに含めて  │
│ 戦略的分析レポートを生成         │
└──────────┬───────────────────────┘
           │
           ▼
  左: 感情スコア棒グラフ (Plotly)
  右: AIサマリーテキスト表示
```

#### 実行SQL — SENTIMENT

```sql
SELECT
    r.REVIEW_ID,
    r.REVIEW_DATE,
    r.RATING,
    r.REVIEW_TEXT,
    ROUND(SNOWFLAKE.CORTEX.SENTIMENT(r.REVIEW_TEXT), 3) AS sentiment_score
FROM EXNOA_DEMO.DMM_GAMES.USER_REVIEWS r
WHERE r.GAME_ID = {game_id}
ORDER BY r.REVIEW_DATE DESC
```

**ポイント**: `SENTIMENT()` は引数にテキストカラムを渡すだけで、事前学習済みモデルが感情スコアを返す。行ごとに実行されるため、レビュー件数分のスコアが一括で取得できる。

#### 実行SQL — COMPLETE (サマリー生成)

```sql
SELECT SNOWFLAKE.CORTEX.COMPLETE(
    'claude-4-sonnet',
    '{プロンプト文字列}'
) AS summary
```

**COMPLETE関数の仕様 (V6)**:
- 引数は2つのみ: `(モデル名, プロンプト文字列)`
- 3引数（オプションオブジェクト）は非対応
- シングルクォートはエスケープ: `.replace("'", "''")`

#### プロンプト設計 (戦略グレード)

```
ロール: モバイル・PCゲーム業界に精通したシニアUXリサーチャー
入力データ: 選択タイトルのレビュー全文（先頭2000文字）
分析フレームワーク（5段階構造）:
  1. 総合評価サマリー — NPS推定、感情クラスター分析
  2. ユーザーセグメント別インサイト — ヘビー/ライト/新規の3軸
  3. 競合・市場文脈での位置づけ — 差別化ポイント、暗黙の競合比較
  4. 戦略的アクション提案（優先度順3つ）— KPIインパクト・実行難易度付き
  5. リスクアラート — 離脱加速の兆候を警告
```

**該当コード**: `dmm_games_analytics.py` 467〜492行目

---

### Tab 3: バナー広告分析 — AI改善提案

**使用Cortex機能**: `COMPLETE()`

#### 処理フロー

```
「低CTRバナーのAI改善提案を生成」ボタンをクリック
        │
        ▼
┌──────────────────────────────────┐
│ CTR最低バナーと最高バナーを特定   │  ← SQL集計
│ banner_df.sort_values("AVG_CTR") │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ COMPLETE() で改善提案を生成       │  ← LLM (claude-4-sonnet)
│ 低CTR vs 高CTRの比較データを      │
│ プロンプトに含めて分析            │
└──────────┬───────────────────────┘
           │
           ▼
  AI改善提案をマークダウンで表示
```

#### データ準備SQL

```sql
-- バナー一覧（CTR/CVR/CPA付き）Top10取得
SELECT
    b.BANNER_ID, b.BANNER_NAME, b.HEADLINE_TEXT, b.CTA_TEXT,
    b.DESIGN_STYLE, b.APPEAL_TYPE, b.CREATIVE_TYPE,
    ROUND(AVG(d.CTR)*100, 4) AS avg_ctr,
    ROUND(AVG(d.CVR)*100, 4) AS avg_cvr,
    ROUND(AVG(d.CPA))        AS avg_cpa
FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS b
LEFT JOIN EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d ON b.BANNER_ID = d.BANNER_ID
GROUP BY 1,2,3,4,5,6,7
ORDER BY avg_ctr DESC NULLS LAST LIMIT 10
```

Pythonで CTR最低(`low_ctr`)と最高(`high_ctr`)を抽出し、両方をプロンプトに含める。

#### プロンプト設計 (戦略グレード)

```
ロール: ゲーム業界専門のデジタル広告クリエイティブディレクター
入力データ:
  - 低パフォーマンスバナー: 名前・コピー・CTA・デザイン・訴求・CTR/CVR/CPA
  - 高パフォーマンスバナー: 同上（ベンチマーク）
  - ターゲットペルソナ: 25〜45歳男性、二次元コンテンツ愛好家
分析フレームワーク（4段階構造）:
  1. 低パフォーマンスの根本原因分析 — コピー・デザイン・訴求軸のギャップ
  2. 改善案3案（異なる訴求軸）— コピー・CTA・デザイン方向性・想定CTR改善率
  3. ABテスト設計案 — テスト変数・サンプルサイズ・判定基準
  4. クリエイティブ運用の中長期提言 — ローテーション戦略・セグメント別出し分け
```

**該当コード**: `dmm_games_analytics.py` 651〜697行目

---

### Tab 4: AI自然言語分析

**使用Cortex機能**: `COMPLETE()`

#### 処理フロー

```
ユーザーが自然言語で質問を入力
        │
        ▼
┌──────────────────────────────────┐
│ Step 1: KPIコンテキストデータ取得 │  ← SQL集計
│ 直近3ヶ月のタイトル別KPIサマリ    │
│ + 広告バナーパフォーマンスデータ   │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ Step 2: プロンプト構築             │
│ KPIデータ + 広告データ + 質問     │
│ → 5段階フレームワークで指示       │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ Step 3: COMPLETE() で回答生成     │  ← LLM (claude-4-sonnet)
└──────────┬───────────────────────┘
           │
           ▼
  AI回答をマークダウンで表示
```

#### コンテキスト取得SQL

```sql
-- KPIサマリ（タイトル別直近3ヶ月平均）
SELECT g.GAME_NAME,
    ROUND(AVG(m.DAU)) AS avg_dau,
    ROUND(AVG(m.MAU)) AS avg_mau,
    ROUND(SUM(m.REVENUE)/1e6, 1) AS revenue_m,
    ROUND(AVG(m.ARPU), 2) AS avg_arpu,
    ROUND(AVG(m.ARPPU), 2) AS avg_arppu,
    ROUND(AVG(m.PAYING_USERS)*100.0/NULLIF(AVG(m.DAU),0), 2) AS pay_rate_pct,
    ROUND(AVG(r.avg_rating), 2) AS avg_rating
FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID = g.GAME_ID
LEFT JOIN (...) r ON g.GAME_ID = r.GAME_ID
WHERE m.METRIC_DATE >= DATEADD('month', -3, (SELECT MAX(METRIC_DATE) FROM ...))
GROUP BY g.GAME_NAME ORDER BY revenue_m DESC

-- 広告バナーパフォーマンスデータ
SELECT b.DESIGN_STYLE, b.APPEAL_TYPE, b.CREATIVE_TYPE,
    ROUND(AVG(d.CTR)*100, 4) AS avg_ctr_pct,
    ROUND(AVG(d.CVR)*100, 4) AS avg_cvr_pct
FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS b
JOIN EXNOA_DEMO.DMM_GAMES.BANNER_DELIVERY d ON b.BANNER_ID = d.BANNER_ID
GROUP BY 1,2,3 ORDER BY avg_ctr_pct DESC
```

**ポイント**: データベースの集計結果を `.to_string(index=False)` でテキスト化し、プロンプトに埋め込む「Retrieval-Augmented Generation (RAG)」パターン。LLMはSnowflakeに直接アクセスしない。

#### プロンプト設計 (戦略グレード)

```
ロール: ゲームプラットフォーム事業の経営戦略コンサルタント
入力データ:
  - ゲームKPIデータ（直近3ヶ月平均）: DAU/MAU/Revenue/ARPU/ARPPU/課金率/評価
  - 広告バナーパフォーマンスデータ: CTR/CVR by デザイン×訴求×クリエイティブ種別
5段階回答フレームワーク:
  Step 1: データファクト — 数値引用、比較軸の併記
  Step 2: 要因仮説 — ユーザー行動・市場動向・タイトル特性の3軸
  Step 3: 業界ベンチマーク比較 — DAU/MAU比率15-25%、PUR2-5%、ARPPU¥800-2500等
  Step 4: 戦略提言 — 短期(1-3ヶ月)/中長期(6ヶ月+)、ROI優先順位付き
  Step 5: モニタリング指標 — 先行/遅行指標、アラート閾値
```

**該当コード**: `dmm_games_analytics.py` 780〜814行目

---

### Tab 5: DMM GAMES AIアシスタント (チャットボット)

**使用Cortex機能**: Cortex Agent REST API → フォールバック: `COMPLETE()`

#### 処理フロー

```
ユーザーがチャットで質問を入力
        │
        ▼
┌──────────────────────────────────┐
│ Step 1: Cortex Agent REST API    │  ← メイン経路
│ POST /api/v2/cortex/agents:run   │
│                                  │
│ Agentが自動的に判断:              │
│   ├→ KPIの質問 → Cortex Analyst  │
│   │   (Semantic View経由でSQL生成)│
│   ├→ 文書の質問 → Cortex Search  │
│   │   (PDF文書をセマンティック検索)│
│   └→ 両方の質問 → 両ツール併用   │
└──────────┬───────────────────────┘
           │
       成功? ─── Yes → 回答表示
           │
          No (APIエラー/タイムアウト)
           │
           ▼
┌──────────────────────────────────┐
│ Step 2: フォールバック            │
│ KPIデータをSQLで取得 →            │
│ COMPLETE() で回答生成             │
└──────────┬───────────────────────┘
           │
           ▼
       回答表示
```

#### メイン経路: Cortex Agent REST API

```python
# エンドポイント構築
snowflake_host = session.get_current_account().lower().replace("_", "-")
api_url = f"https://{snowflake_host}.snowflakecomputing.com/api/v2/cortex/agents:run"

# 認証（SiSセッションのトークンを流用）
token = session.connection.rest.token
headers = {
    "Authorization": f'Snowflake Token="{token}"',
    "Content-Type": "application/json"
}

# リクエストペイロード
payload = {
    "model": "claude-4-sonnet",
    "agent": "EXNOA_DEMO.AGENTS.DMM_GAMES_AI_AGENT",
    "messages": [
        {"role": "user", "content": [{"type": "text", "text": user_input}]}
    ],
    "stream": False
}

resp = requests.post(api_url, json=payload, headers=headers, timeout=60)
```

**ポイント**:
- SiS内から `requests` ライブラリでSnowflake REST APIを直接呼び出す
- 認証トークンは `session.connection.rest.token` から取得（SiSの特権）
- Agent側がKPI質問かドキュメント質問かを自動判断してツールを選択

#### レスポンスパース

```python
resp_json = resp.json()
answer = ""
for choice in resp_json.get("choices", []):
    msg_content = choice.get("message", {}).get("content", [])
    for c in msg_content:
        if isinstance(c, dict) and c.get("type") == "text":
            answer += c.get("text", "")
        elif isinstance(c, str):
            answer += c
```

#### フォールバック経路: COMPLETE関数

Agent APIが失敗した場合（ネットワークエラー、タイムアウト等）、直接 `COMPLETE()` を呼び出す。

```sql
-- KPIコンテキスト取得
SELECT g.GAME_NAME,
    ROUND(AVG(m.DAU)) avg_dau,
    ROUND(SUM(m.REVENUE)/1e6,1) rev_m,
    ROUND(AVG(m.ARPPU)) avg_arppu
FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS m
JOIN EXNOA_DEMO.DMM_GAMES.GAME_TITLES g ON m.GAME_ID=g.GAME_ID
WHERE m.METRIC_DATE >= DATEADD('month',-3,
    (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
GROUP BY g.GAME_NAME ORDER BY rev_m DESC

-- COMPLETE呼び出し
SELECT SNOWFLAKE.CORTEX.COMPLETE('claude-4-sonnet', '{プロンプト}') AS a
```

#### フォールバックプロンプト設計

```
ロール: DMM GAMES プラットフォーム専属の経営戦略AIアドバイザー
入力データ: タイトル別KPIサマリ（DAU/売上/ARPPU）
回答ガイドライン（5段階）:
  1. データ事実 — 具体的数値とともに端的に述べる
  2. 要因仮説 — ユーザー行動・市場環境・タイトル特性の観点
  3. 業界ベンチマーク比較 — DAU/MAU比率・PUR・ARPPU等
  4. アクションプラン — 短期/中長期、優先度付き
  5. KPIインパクト推定 — 定量的な予測
注記: Cortex Agent利用不可のため限定データである旨を透明に告知
```

**該当コード**: `dmm_games_analytics.py` 946〜963行目

---

## Cortex Agent（Snowflake Intelligence）の裏側

### 構成要素

```
┌─────────────────────────────────────────┐
│         DMM_GAMES_AI_AGENT              │
│         (EXNOA_DEMO.AGENTS)             │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │ Orchestration Model: auto       │    │
│  │ (Snowflakeが最適モデルを自動選択)│    │
│  └─────────────────────────────────┘    │
│                                         │
│  ┌──────────────┐  ┌────────────────┐   │
│  │ Tool 1:      │  │ Tool 2:        │   │
│  │ GameKPI      │  │ EXNOAKnowledge │   │
│  │ Analyst      │  │ Search         │   │
│  │              │  │                │   │
│  │ cortex_      │  │ cortex_search  │   │
│  │ analyst_     │  │                │   │
│  │ text_to_sql  │  │                │   │
│  └──────┬───────┘  └───────┬────────┘   │
│         │                  │            │
│         ▼                  ▼            │
│  Semantic View        Search Service   │
│  GAME_KPI_ANALYTICS   EXNOA_KNOWLEDGE_ │
│                       SEARCH           │
└─────────────────────────────────────────┘
```

### Semantic View の役割

Cortex Analystが自然言語をSQLに変換する際の「意味辞書」として機能する。

```
自然言語: 「刀剣乱舞の先月の売上は？」
    │
    ▼ Cortex Analyst (Semantic View参照)
    │
    │  GAME_NAME synonyms: ゲーム名, タイトル
    │  REVENUE synonyms: 売上, 日次売上
    │  METRIC_DATE synonyms: 計測日, 日付
    │
    ▼ 生成SQL:
SELECT SUM(REVENUE) FROM DAILY_METRICS m
JOIN GAME_TITLES g ON m.GAME_ID = g.GAME_ID
WHERE g.GAME_NAME = '刀剣乱舞ONLINE'
AND METRIC_DATE >= DATEADD('month', -1, CURRENT_DATE())
```

**Semantic Viewの定義規模**:

| セクション | 件数 | 内容 |
|-----------|------|------|
| tables | 6 | GAME_TITLES, DAILY_METRICS, AD_CAMPAIGNS, AD_BANNERS, BANNER_DELIVERY, USER_REVIEWS |
| facts | 18 | DAU, MAU, NEW_USERS, REVENUE, ARPU, ARPPU, IMPRESSIONS, CTR, CVR等 |
| dimensions | 19 | GAME_NAME, GENRE, PLATFORM, METRIC_DATE, CAMPAIGN_NAME, BANNER_NAME等 |
| metrics | 17 | SUM/AVG集計定義（TOTAL_DAU, AVG_ARPU, TOTAL_REVENUE等） |

全ての日本語は `synonyms` に格納。`comment` にはビジネス的な説明を記載。

### Cortex Search Service の役割

PDF文書をチャンク分割してベクトル化し、セマンティック検索を提供する。

```
PDF文書（ステージ: EXNOA_DEMO.KNOWLEDGE.DOCUMENTS_STAGE）
    │
    ▼ 事前処理（Cortex Search Service作成時）
    │
    ▼ テキスト抽出 → チャンク分割 → ベクトル埋め込み
    │
    ▼ Cortex Search Service (17チャンク)
      EXNOA_DEMO.KNOWLEDGE.EXNOA_KNOWLEDGE_SEARCH
```

---

## Agent DDL (参考)

```sql
CREATE OR REPLACE AGENT EXNOA_DEMO.AGENTS.DMM_GAMES_AI_AGENT
FROM SPECIFICATION $$
{
  "models": {"orchestration": "auto"},
  "instructions": {
    "orchestration": "あなたはDMM GAMESのデータアナリストAI...",
    "response": "回答は日本語で...",
    "sample_questions": [
      {"question": "ゲームタイトル別の月次売上推移を教えて"},
      {"question": "刀剣乱舞ONLINEのDAUとARPUの傾向は？"},
      ...
    ]
  },
  "tools": [
    {"tool_spec": {"type": "cortex_analyst_text_to_sql",
                   "name": "GameKPIAnalyst", ...}},
    {"tool_spec": {"type": "cortex_search",
                   "name": "EXNOAKnowledgeSearch", ...}}
  ],
  "tool_resources": {
    "GameKPIAnalyst": {"semantic_view": "EXNOA_DEMO.AGENTS.GAME_KPI_ANALYTICS"},
    "EXNOAKnowledgeSearch": {"search_service": "EXNOA_DEMO.KNOWLEDGE.EXNOA_KNOWLEDGE_SEARCH"}
  }
}
$$;
```

---

## 共通技術パターン

### 1. COMPLETE関数の呼び出しパターン

```python
# 全Tab共通パターン
prompt = f"""ロール設定...
入力データ: {data_string}
質問/分析対象: {user_question}
分析フレームワーク..."""

result = run_query(f"""
    SELECT SNOWFLAKE.CORTEX.COMPLETE(
        'claude-4-sonnet',
        '{prompt.replace("'", "''")}'
    ) AS answer
""")

# レスポンスパース（JSONの場合とプレーンテキストの場合がある）
raw = result.iloc[0]["ANSWER"]
try:
    answer = json.loads(raw)["choices"][0]["messages"]
except Exception:
    answer = raw
```

### 2. 日付範囲の処理

ダミーデータの最終日（2024-12-31）と実行日のズレを吸収するため、全クエリで `MAX(METRIC_DATE)` を基準にしている。

```sql
-- NG: CURRENT_DATE()は2026年なのでデータが取れない
WHERE METRIC_DATE >= DATEADD('month', -3, CURRENT_DATE())

-- OK: データの最終日を基準にする
WHERE METRIC_DATE >= DATEADD('month', -3,
    (SELECT MAX(METRIC_DATE) FROM EXNOA_DEMO.DMM_GAMES.DAILY_METRICS))
```

### 3. キャッシュ戦略

```python
@st.cache_data(ttl=300)  # 5分間キャッシュ
def run_query(sql: str) -> pd.DataFrame:
    return session.sql(sql).to_pandas()
```

全SQLクエリはこの `run_query()` 関数を経由し、同一クエリは5分間再実行されない。

---

## ファイル構成

```
exnoa_demo/
├── streamlit/
│   ├── dmm_games_analytics.py    # メインSiSアプリ (982行)
│   └── environment.yml           # Python依存関係
├── setup/
│   └── 04_cortex_setup.sql       # Semantic View + Agent DDL (164行)
├── pdfs/                         # Cortex Search用PDF文書
└── AI機能ロジック解説.md          # 本ドキュメント
```

## 依存関係 (environment.yml)

```yaml
name: sf_env
channels:
  - snowflake
dependencies:
  - streamlit=1.41.0
  - plotly=5.24.1
  - pandas
  - requests          # Tab 5 Agent REST API呼び出し用
```
