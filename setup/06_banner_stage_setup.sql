-- ============================================================
-- EXNOA / DMM GAMES Snowflake Demo - Banner Image Stage Setup
-- バナー画像ステージ作成 + アップロード + テーブル拡張
-- ============================================================

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;
USE DATABASE EXNOA_DEMO;
USE SCHEMA DMM_GAMES;

-- ============================================================
-- 1. バナー画像用ステージ作成（DIRECTORY有効化）
-- ============================================================
CREATE OR REPLACE STAGE EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE
    DIRECTORY = (ENABLE = TRUE)
    ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE')
    COMMENT = 'バナー広告画像ファイル用ステージ（Cortex AI画像分析用）';

-- ============================================================
-- 2. バナー画像をアップロード
--    ローカルの banners/ ディレクトリから PUT
-- ============================================================
-- ※ SnowSQL または Snowflake CLI から実行:
-- PUT file://banners/banner_*.png @EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;

-- ============================================================
-- 3. AD_BANNERSテーブルに IMAGE_PATH カラムを追加
-- ============================================================
ALTER TABLE EXNOA_DEMO.DMM_GAMES.AD_BANNERS
    ADD COLUMN IF NOT EXISTS IMAGE_PATH VARCHAR(200);

-- 各バナーのステージパスを設定
UPDATE EXNOA_DEMO.DMM_GAMES.AD_BANNERS
    SET IMAGE_PATH = 'banner_' || BANNER_ID || '.png';

-- ============================================================
-- 4. ディレクトリテーブルをリフレッシュ
-- ============================================================
ALTER STAGE EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE REFRESH;

-- ============================================================
-- 5. 確認
-- ============================================================
-- アップロード済みファイル一覧
SELECT * FROM DIRECTORY(@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE);

-- IMAGE_PATHカラム確認
SELECT BANNER_ID, BANNER_NAME, BANNER_SIZE, IMAGE_PATH
FROM EXNOA_DEMO.DMM_GAMES.AD_BANNERS
ORDER BY BANNER_ID;

-- Cortex AI画像分析テスト（1件目で動作確認）
-- SELECT AI_COMPLETE(
--     'claude-4-sonnet',
--     'このバナー広告画像の内容を日本語で詳しく説明してください。',
--     TO_FILE('@EXNOA_DEMO.DMM_GAMES.BANNER_IMAGES_STAGE', 'banner_1.png')
-- ) AS ai_description;
