-- ============================================================
-- EXNOA / DMM GAMES Snowflake Demo - Knowledge Setup
-- PDFドキュメントの処理 → Cortex Search サービス作成
-- ============================================================
-- 前提: PDFファイルが @EXNOA_DEMO.KNOWLEDGE.DOCUMENTS_STAGE に
--       アップロード済みであること
-- PUT コマンド（snowsql / snow CLI から実行）:
--   PUT file:///Users/kfukamori/exnoa_demo/pdfs/*.pdf
--       @EXNOA_DEMO.KNOWLEDGE.DOCUMENTS_STAGE AUTO_COMPRESS=FALSE;
-- ============================================================

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;
USE DATABASE EXNOA_DEMO;
USE SCHEMA KNOWLEDGE;

-- ============================================================
-- 1. ナレッジチャンクテーブル（Cortex Search 用）
-- ============================================================

CREATE OR REPLACE TABLE EXNOA_DEMO.KNOWLEDGE.KNOWLEDGE_CHUNKS (
  CHUNK_ID      NUMBER AUTOINCREMENT PRIMARY KEY,
  DOC_FILENAME  VARCHAR(500)   COMMENT 'PDFファイル名',
  DOC_TITLE     VARCHAR(500)   COMMENT 'ドキュメントタイトル',
  CHUNK_INDEX   NUMBER         COMMENT 'チャンク番号（0始まり）',
  CHUNK_TEXT    VARCHAR(8000)  COMMENT 'チャンクテキスト（500〜800字）',
  CREATED_AT    TIMESTAMP_NTZ  DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================================
-- 2. PDFからテキスト抽出 → チャンキング → KNOWLEDGE_CHUNKS挿入
--    SNOWFLAKE.CORTEX.PARSE_DOCUMENT を使用
-- ============================================================

-- 2.1 PDFテキストを一時テーブルに抽出
CREATE OR REPLACE TEMPORARY TABLE EXNOA_DEMO.KNOWLEDGE.PDF_RAW_TEXT AS
SELECT
  RELATIVE_PATH                                                    AS filename,
  CASE
    WHEN RELATIVE_PATH ILIKE '%annual_report%'      THEN 'EXNOA年次事業報告書 2024'
    WHEN RELATIVE_PATH ILIKE '%marketing_strategy%' THEN 'DMM GAMESマーケティング戦略2025'
    WHEN RELATIVE_PATH ILIKE '%touken_ranbu%'        THEN '刀剣乱舞ONLINE タイトル分析レポート'
    WHEN RELATIVE_PATH ILIKE '%kancolle%'            THEN '艦隊これくしょん -艦これ- 長期運営レポート'
    WHEN RELATIVE_PATH ILIKE '%ai_data_strategy%'   THEN 'EXNOA AI・データ活用戦略 2025'
    ELSE RELATIVE_PATH
  END                                                              AS doc_title,
  SNOWFLAKE.CORTEX.PARSE_DOCUMENT(
    BUILD_STAGE_FILE_URL('@EXNOA_DEMO.KNOWLEDGE.DOCUMENTS_STAGE', RELATIVE_PATH),
    {'mode': 'LAYOUT'}
  ):content::VARCHAR                                               AS full_text
FROM DIRECTORY(@EXNOA_DEMO.KNOWLEDGE.DOCUMENTS_STAGE)
WHERE RELATIVE_PATH ILIKE '%.pdf';

-- 確認
SELECT filename, doc_title, LENGTH(full_text) AS text_len FROM EXNOA_DEMO.KNOWLEDGE.PDF_RAW_TEXT;

-- 2.2 テキストを 700 文字ごとにチャンキング（100文字オーバーラップ）
INSERT INTO EXNOA_DEMO.KNOWLEDGE.KNOWLEDGE_CHUNKS (DOC_FILENAME, DOC_TITLE, CHUNK_INDEX, CHUNK_TEXT)
WITH RECURSIVE splitter AS (
  -- 初期: 各ドキュメントのチャンク0
  SELECT
    filename,
    doc_title,
    0                                            AS chunk_idx,
    SUBSTR(full_text, 1, 700)                    AS chunk_text,
    full_text,
    LENGTH(full_text)                            AS total_len
  FROM EXNOA_DEMO.KNOWLEDGE.PDF_RAW_TEXT
  WHERE LENGTH(full_text) > 0

  UNION ALL

  -- 再帰: 600文字ずつ進む（100文字オーバーラップ）
  SELECT
    filename,
    doc_title,
    chunk_idx + 1,
    SUBSTR(full_text, (chunk_idx + 1) * 600 + 1, 700),
    full_text,
    total_len
  FROM splitter
  WHERE (chunk_idx + 1) * 600 + 1 <= total_len
    AND LENGTH(SUBSTR(full_text, (chunk_idx + 1) * 600 + 1, 700)) > 50
)
SELECT
  filename,
  doc_title,
  chunk_idx,
  chunk_text
FROM splitter
WHERE LENGTH(TRIM(chunk_text)) > 50
ORDER BY filename, chunk_idx;

-- 確認
SELECT
  DOC_TITLE,
  COUNT(*)            AS chunk_count,
  AVG(LENGTH(CHUNK_TEXT)) AS avg_chunk_len
FROM EXNOA_DEMO.KNOWLEDGE.KNOWLEDGE_CHUNKS
GROUP BY DOC_TITLE
ORDER BY DOC_TITLE;

-- ============================================================
-- 3. Cortex Search Service 作成
-- ============================================================

CREATE OR REPLACE CORTEX SEARCH SERVICE EXNOA_DEMO.KNOWLEDGE.EXNOA_KNOWLEDGE_SEARCH
  ON CHUNK_TEXT
  ATTRIBUTES DOC_TITLE, DOC_FILENAME
  WAREHOUSE = COMPUTE_WH
  TARGET_LAG = '1 hour'
  COMMENT = 'EXNOAナレッジドキュメント検索サービス。事業報告書・マーケティング戦略・タイトル分析レポートをセマンティック検索可能にする。'
  AS (
    SELECT
      CHUNK_TEXT,
      DOC_TITLE,
      DOC_FILENAME,
      CHUNK_INDEX
    FROM EXNOA_DEMO.KNOWLEDGE.KNOWLEDGE_CHUNKS
  );

-- 確認
SHOW CORTEX SEARCH SERVICES IN SCHEMA EXNOA_DEMO.KNOWLEDGE;

-- 動作テスト
SELECT PARSE_JSON(
  SNOWFLAKE.CORTEX.SEARCH_PREVIEW(
    'EXNOA_DEMO.KNOWLEDGE.EXNOA_KNOWLEDGE_SEARCH',
    '{
      "query": "DMM GAMESのマーケティング戦略とROI",
      "columns": ["CHUNK_TEXT","DOC_TITLE"],
      "limit": 3
    }'
  )
) AS search_result;
