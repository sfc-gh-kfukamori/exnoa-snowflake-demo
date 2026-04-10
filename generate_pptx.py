#!/usr/bin/env python3
"""
DMM GAMES Intelligence Hub — AI機能ロジック解説 PowerPoint生成スクリプト
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# --- カラーパレット ---
BG_DARK = RGBColor(0x0f, 0x17, 0x2a)
BG_CARD = RGBColor(0x1e, 0x29, 0x3b)
BG_CODE = RGBColor(0x1a, 0x1a, 0x2e)
ACCENT_BLUE = RGBColor(0x29, 0xb5, 0xe8)
ACCENT_LIGHT = RGBColor(0x38, 0xbd, 0xf8)
WHITE = RGBColor(0xff, 0xff, 0xff)
GRAY = RGBColor(0x94, 0xa3, 0xb8)
LIGHT_GRAY = RGBColor(0xe2, 0xe8, 0xf0)
GREEN = RGBColor(0x4a, 0xde, 0x80)
ORANGE = RGBColor(0xf5, 0x9e, 0x0b)
RED = RGBColor(0xf8, 0x71, 0x71)
PURPLE = RGBColor(0x8b, 0x5c, 0xf6)

FONT_JP = "Noto Sans JP"
FONT_CODE = "Menlo"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def set_slide_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text, font_size=14,
                color=LIGHT_GRAY, bold=False, alignment=PP_ALIGN.LEFT,
                font_name=FONT_JP):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top),
                                     Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_multiline_textbox(slide, left, top, width, height, lines,
                          font_size=12, color=LIGHT_GRAY, line_spacing=1.3,
                          font_name=FONT_JP):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top),
                                     Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        text = line.get("text", "") if isinstance(line, dict) else line
        p.text = text
        p.font.size = Pt(line.get("size", font_size) if isinstance(line, dict) else font_size)
        p.font.color.rgb = line.get("color", color) if isinstance(line, dict) else color
        p.font.bold = line.get("bold", False) if isinstance(line, dict) else False
        p.font.name = line.get("font", font_name) if isinstance(line, dict) else font_name
        p.space_after = Pt(2)
    return txBox


def add_rounded_rect(slide, left, top, width, height, fill_color=BG_CARD,
                     border_color=None, text="", font_size=11,
                     font_color=LIGHT_GRAY, bold=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1.5)
    else:
        shape.line.fill.background()
    if text:
        tf = shape.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.color.rgb = font_color
        p.font.bold = bold
        p.font.name = FONT_JP
    return shape


def add_arrow_down(slide, cx, top, length=0.4):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.DOWN_ARROW,
        Inches(cx - 0.15), Inches(top), Inches(0.3), Inches(length)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()
    return shape


def add_arrow_right(slide, left, cy, length=0.5):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW,
        Inches(left), Inches(cy - 0.12), Inches(length), Inches(0.24)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()
    return shape


def add_section_header(slide, text):
    add_rounded_rect(slide, 0.4, 0.3, 12.5, 0.7, fill_color=BG_CARD,
                     border_color=ACCENT_BLUE, text=text, font_size=22,
                     font_color=WHITE, bold=True)


def add_code_block(slide, left, top, width, height, code_text, font_size=9):
    shape = add_rounded_rect(slide, left, top, width, height,
                             fill_color=BG_CODE, border_color=RGBColor(0x33, 0x41, 0x55))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, line in enumerate(code_text.split("\n")):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size)
        p.font.color.rgb = RGBColor(0xa5, 0xf3, 0xfc)
        p.font.name = FONT_CODE
        p.space_after = Pt(0)
        p.space_before = Pt(0)
    return shape


# ================================================================
# Slide 1: 表紙
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
set_slide_bg(slide)

# タイトルエリア
add_rounded_rect(slide, 1.5, 1.5, 10.3, 4.0, fill_color=BG_CARD,
                 border_color=ACCENT_BLUE)
add_textbox(slide, 2.0, 1.8, 9.3, 0.8,
            "DMM GAMES Intelligence Hub",
            font_size=36, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 2.0, 2.7, 9.3, 0.6,
            "AI機能ロジック解説書",
            font_size=28, color=ACCENT_LIGHT, bold=True, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 2.0, 3.5, 9.3, 0.4,
            "Streamlit in Snowflake × Cortex AI × Cortex Agent",
            font_size=16, color=GRAY, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 2.0, 4.2, 9.3, 0.4,
            "合同会社EXNOA 様向け Snowflake デモ",
            font_size=14, color=GRAY, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 0.5, 6.5, 12.3, 0.4,
            "Powered by Snowflake Cortex AI",
            font_size=12, color=ACCENT_BLUE, alignment=PP_ALIGN.RIGHT)


# ================================================================
# Slide 2: 全体アーキテクチャ
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "全体アーキテクチャ")

# SiSアプリボックス
add_rounded_rect(slide, 0.5, 1.3, 12.3, 2.8, fill_color=BG_CARD,
                 border_color=RGBColor(0x33, 0x41, 0x55))
add_textbox(slide, 0.7, 1.35, 4, 0.35,
            "Streamlit in Snowflake (SiS)", font_size=13, color=ACCENT_BLUE, bold=True)

# 5つのタブ
tabs = [
    ("Tab 1\nKPIダッシュボード", GRAY, "SQLのみ"),
    ("Tab 2\nタイトル分析", GREEN, "SENTIMENT\n+ COMPLETE"),
    ("Tab 3\nバナー広告分析", ORANGE, "COMPLETE"),
    ("Tab 4\nAI自然言語分析", PURPLE, "COMPLETE\n(RAGパターン)"),
    ("Tab 5\nAIアシスタント", ACCENT_BLUE, "Agent REST API\n+ COMPLETE"),
]
for i, (label, color, ai_label) in enumerate(tabs):
    x = 0.8 + i * 2.4
    add_rounded_rect(slide, x, 1.85, 2.1, 0.9, fill_color=BG_DARK,
                     border_color=color, text=label, font_size=10,
                     font_color=WHITE, bold=True)
    add_textbox(slide, x, 2.85, 2.1, 0.5, ai_label,
                font_size=8, color=color, alignment=PP_ALIGN.CENTER)

# 矢印
for i in range(5):
    cx = 0.8 + i * 2.4 + 1.05
    add_arrow_down(slide, cx, 3.4, 0.35)

# Cortexサービス層
add_rounded_rect(slide, 0.5, 4.0, 12.3, 0.5, fill_color=BG_CARD,
                 border_color=ACCENT_BLUE,
                 text="Snowflake Cortex AI サービス層",
                 font_size=14, font_color=ACCENT_LIGHT, bold=True)

# 3つのサービスボックス
services = [
    ("Cortex AI Functions\n\nSENTIMENT()\nCOMPLETE()\n\nModel: claude-4-sonnet", ACCENT_LIGHT),
    ("Semantic View\n(Cortex Analyst)\n\nGAME_KPI_ANALYTICS\n6テーブル / 18ファクト\n19ディメンション / 17メトリクス", GREEN),
    ("Cortex Search Service\n\nEXNOA_KNOWLEDGE_SEARCH\n17チャンク (PDF文書)\nセマンティック検索", ORANGE),
]
for i, (text, color) in enumerate(services):
    x = 0.7 + i * 4.1
    add_rounded_rect(slide, x, 4.8, 3.8, 2.2, fill_color=BG_DARK,
                     border_color=color, text=text, font_size=10,
                     font_color=LIGHT_GRAY)


# ================================================================
# Slide 3: Cortex AIサービス一覧
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "使用している Cortex AI サービス一覧")

rows = [
    ("サービス", "説明", "利用箇所", True, ACCENT_BLUE),
    ("SNOWFLAKE.CORTEX\n.SENTIMENT()", "テキストの感情スコアを\n-1.0〜+1.0で自動算出", "Tab 2\nレビュー分析", False, LIGHT_GRAY),
    ("SNOWFLAKE.CORTEX\n.COMPLETE()", "LLMにプロンプトを送り\n自然言語の回答を生成\nModel: claude-4-sonnet", "Tab 2, 3, 4, 5\n全AI機能", False, LIGHT_GRAY),
    ("Cortex Agent\nREST API", "Agent経由で Analyst +\nSearch を統合的に呼び出し\nPOST /api/v2/cortex/agents:run", "Tab 5\nメイン経路", False, LIGHT_GRAY),
    ("Semantic View\n(Cortex Analyst)", "自然言語→SQL変換のための\n意味モデル（辞書）定義\n日本語synonyms対応", "Tab 5\nAgent経由", False, LIGHT_GRAY),
    ("Cortex Search\nService", "PDF文書のチャンク分割→\nベクトル化→セマンティック検索", "Tab 5\nAgent経由", False, LIGHT_GRAY),
]
for i, (col1, col2, col3, is_header, color) in enumerate(rows):
    y = 1.3 + i * 0.95
    fill = ACCENT_BLUE if is_header else BG_CARD
    fc = WHITE if is_header else color
    add_rounded_rect(slide, 0.5, y, 3.5, 0.85, fill_color=fill if is_header else BG_CARD,
                     border_color=RGBColor(0x33, 0x41, 0x55),
                     text=col1, font_size=11 if not is_header else 12,
                     font_color=ACCENT_LIGHT if not is_header else WHITE, bold=is_header)
    add_rounded_rect(slide, 4.1, y, 5.0, 0.85, fill_color=fill if is_header else BG_CARD,
                     border_color=RGBColor(0x33, 0x41, 0x55),
                     text=col2, font_size=11 if not is_header else 12,
                     font_color=fc, bold=is_header)
    add_rounded_rect(slide, 9.2, y, 3.6, 0.85, fill_color=fill if is_header else BG_CARD,
                     border_color=RGBColor(0x33, 0x41, 0x55),
                     text=col3, font_size=11 if not is_header else 12,
                     font_color=fc, bold=is_header)


# ================================================================
# Slide 4: Tab 2 レビュー感情分析
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "Tab 2: レビュー感情分析 — SENTIMENT + COMPLETE")

# 処理フロー（左側）
add_textbox(slide, 0.6, 1.2, 5, 0.4, "処理フロー", font_size=16,
            color=ACCENT_LIGHT, bold=True)

flow_steps = [
    ("ボタン: 「AIレビュー分析を実行」", BG_CARD, WHITE),
    ("Step 1: SENTIMENT()\n各レビューに感情スコア付与\n(-1.0 〜 +1.0)", BG_DARK, GREEN),
    ("Step 2: COMPLETE()\nレビュー全文 → claude-4-sonnet\n戦略的分析レポート生成", BG_DARK, ACCENT_LIGHT),
    ("結果表示\n左: 感情スコア棒グラフ (Plotly)\n右: AIサマリーテキスト", BG_CARD, WHITE),
]
for i, (text, bg, fc) in enumerate(flow_steps):
    y = 1.7 + i * 1.25
    add_rounded_rect(slide, 0.6, y, 5.5, 1.05, fill_color=bg,
                     border_color=fc, text=text, font_size=10, font_color=fc)
    if i < len(flow_steps) - 1:
        add_arrow_down(slide, 3.35, y + 1.05, 0.2)

# プロンプト設計（右側）
add_textbox(slide, 6.5, 1.2, 6, 0.4, "プロンプト設計（戦略グレード）",
            font_size=16, color=ACCENT_LIGHT, bold=True)

prompt_lines = [
    {"text": "ロール: シニアUXリサーチャー", "size": 11, "color": ACCENT_LIGHT, "bold": True},
    {"text": "入力: 選択タイトルのレビュー全文(先頭2000字)", "size": 10, "color": GRAY},
    {"text": "", "size": 6},
    {"text": "分析フレームワーク（5段階構造）:", "size": 11, "color": WHITE, "bold": True},
    {"text": "1. 総合評価サマリー", "size": 10, "color": GREEN},
    {"text": "   NPS推定、感情クラスター分析", "size": 9, "color": GRAY},
    {"text": "2. ユーザーセグメント別インサイト", "size": 10, "color": GREEN},
    {"text": "   ヘビー/ライト/新規ユーザーの3軸", "size": 9, "color": GRAY},
    {"text": "3. 競合・市場文脈での位置づけ", "size": 10, "color": GREEN},
    {"text": "   差別化ポイント、暗黙の競合比較", "size": 9, "color": GRAY},
    {"text": "4. 戦略的アクション提案（3つ）", "size": 10, "color": GREEN},
    {"text": "   KPIインパクト・実行難易度付き", "size": 9, "color": GRAY},
    {"text": "5. リスクアラート", "size": 10, "color": RED},
    {"text": "   離脱加速の兆候を警告", "size": 9, "color": GRAY},
]
add_rounded_rect(slide, 6.5, 1.7, 6.3, 5.0, fill_color=BG_CARD,
                 border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, 6.7, 1.8, 5.9, 4.8, prompt_lines)

# 実行SQLサンプル
add_code_block(slide, 0.6, 6.7, 12.2, 0.6,
               "SELECT ROUND(SNOWFLAKE.CORTEX.SENTIMENT(r.REVIEW_TEXT), 3) AS sentiment_score  -- 感情分析\n"
               "SELECT SNOWFLAKE.CORTEX.COMPLETE('claude-4-sonnet', '{prompt}') AS summary      -- サマリー生成",
               font_size=9)


# ================================================================
# Slide 5: Tab 3 バナー広告AI改善
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "Tab 3: バナー広告AI改善提案 — COMPLETE")

# 処理フロー（左）
add_textbox(slide, 0.6, 1.2, 5, 0.4, "処理フロー", font_size=16,
            color=ACCENT_LIGHT, bold=True)

flow3 = [
    ("ボタン: 「低CTRバナーのAI改善提案を生成」", BG_CARD, WHITE),
    ("CTR最低 vs 最高バナーを特定\nbanner_df.sort_values('AVG_CTR')", BG_DARK, ORANGE),
    ("COMPLETE() で改善提案生成\n低CTR vs 高CTR比較データ +\nターゲットペルソナ情報をプロンプトに", BG_DARK, ACCENT_LIGHT),
    ("AI改善提案をマークダウン表示", BG_CARD, WHITE),
]
for i, (text, bg, fc) in enumerate(flow3):
    y = 1.7 + i * 1.25
    add_rounded_rect(slide, 0.6, y, 5.5, 1.05, fill_color=bg,
                     border_color=fc, text=text, font_size=10, font_color=fc)
    if i < len(flow3) - 1:
        add_arrow_down(slide, 3.35, y + 1.05, 0.2)

# プロンプト設計（右）
add_textbox(slide, 6.5, 1.2, 6, 0.4, "プロンプト設計（戦略グレード）",
            font_size=16, color=ACCENT_LIGHT, bold=True)

prompt3 = [
    {"text": "ロール: ゲーム業界専門デジタル広告CD", "size": 11, "color": ACCENT_LIGHT, "bold": True},
    {"text": "入力データ:", "size": 10, "color": WHITE, "bold": True},
    {"text": " ・低パフォーマンスバナー (名前/コピー/CTA/CTR/CVR/CPA)", "size": 9, "color": GRAY},
    {"text": " ・高パフォーマンスバナー (ベンチマーク参考)", "size": 9, "color": GRAY},
    {"text": " ・ターゲット: 25-45歳男性、二次元コンテンツ愛好家", "size": 9, "color": GRAY},
    {"text": "", "size": 6},
    {"text": "分析フレームワーク（4段階構造）:", "size": 11, "color": WHITE, "bold": True},
    {"text": "1. 低パフォーマンスの根本原因分析", "size": 10, "color": ORANGE},
    {"text": "   コピー・デザイン・訴求軸のギャップ分析", "size": 9, "color": GRAY},
    {"text": "2. 改善案3案（異なる訴求軸）", "size": 10, "color": ORANGE},
    {"text": "   コピー/CTA/デザイン方向性/想定CTR改善率", "size": 9, "color": GRAY},
    {"text": "3. ABテスト設計案", "size": 10, "color": ORANGE},
    {"text": "   テスト変数・サンプルサイズ・判定基準", "size": 9, "color": GRAY},
    {"text": "4. クリエイティブ運用の中長期提言", "size": 10, "color": ORANGE},
    {"text": "   ローテーション戦略・セグメント別出し分け", "size": 9, "color": GRAY},
]
add_rounded_rect(slide, 6.5, 1.7, 6.3, 5.0, fill_color=BG_CARD,
                 border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, 6.7, 1.8, 5.9, 4.8, prompt3)


# ================================================================
# Slide 6: Tab 4 AI自然言語分析
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "Tab 4: AI自然言語分析 — RAGパターン × COMPLETE")

# RAGパターン図解（左）
add_textbox(slide, 0.6, 1.2, 5, 0.4, "RAGパターン処理フロー", font_size=16,
            color=ACCENT_LIGHT, bold=True)

flow4 = [
    ("ユーザーが自然言語で質問を入力", BG_CARD, WHITE),
    ("Step 1: SQL集計でコンテキスト取得\n・タイトル別KPI（DAU/MAU/売上/ARPU/ARPPU/課金率/評価）\n・広告バナーパフォーマンス（CTR/CVR by属性）", BG_DARK, GREEN),
    ("Step 2: プロンプト構築\nKPIデータ + 広告データ + 質問\n→ 5段階フレームワークで指示", BG_DARK, ACCENT_LIGHT),
    ("Step 3: COMPLETE('claude-4-sonnet', prompt)\nAI回答をマークダウンで表示", BG_DARK, PURPLE),
]
for i, (text, bg, fc) in enumerate(flow4):
    y = 1.7 + i * 1.3
    add_rounded_rect(slide, 0.6, y, 5.8, 1.1, fill_color=bg,
                     border_color=fc, text=text, font_size=10, font_color=fc)
    if i < len(flow4) - 1:
        add_arrow_down(slide, 3.5, y + 1.1, 0.2)

# 5段階フレームワーク（右）
add_textbox(slide, 6.8, 1.2, 6, 0.4, "5段階回答フレームワーク",
            font_size=16, color=ACCENT_LIGHT, bold=True)

fw_items = [
    ("Step 1: データファクト", "質問に直接回答する数値を提示、比較軸を併記", ACCENT_LIGHT),
    ("Step 2: 要因仮説", "ユーザー行動・市場動向・タイトル特性の3軸で仮説", GREEN),
    ("Step 3: 業界ベンチマーク比較", "DAU/MAU比率15-25%、PUR2-5%、\nARPPU¥800-2500等と比較", ORANGE),
    ("Step 4: 戦略提言", "短期(1-3ヶ月) / 中長期(6ヶ月+)\nROI優先順位付きで提案", PURPLE),
    ("Step 5: モニタリング指標", "先行/遅行指標を各2-3個\nアラート閾値の目安を提示", RED),
]
for i, (title, desc, color) in enumerate(fw_items):
    y = 1.7 + i * 1.1
    add_rounded_rect(slide, 6.8, y, 5.8, 0.95, fill_color=BG_CARD,
                     border_color=color, text=f"{title}\n{desc}",
                     font_size=10, font_color=color)

# ポイント
add_rounded_rect(slide, 0.6, 6.5, 12.2, 0.7, fill_color=BG_CODE,
                 border_color=ACCENT_BLUE,
                 text="ポイント: LLMはSnowflakeに直接アクセスしない。SQLの集計結果を .to_string() でテキスト化し、プロンプトに埋め込む「RAG」パターン",
                 font_size=11, font_color=ACCENT_LIGHT)


# ================================================================
# Slide 7: Tab 5 AIアシスタント
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "Tab 5: AIアシスタント — Cortex Agent + フォールバック")

# メイン経路（左）
add_textbox(slide, 0.6, 1.2, 5.5, 0.4, "メイン経路: Cortex Agent REST API",
            font_size=15, color=GREEN, bold=True)

main_flow = [
    ("ユーザーがチャットで質問入力", BG_CARD, WHITE),
    ("POST /api/v2/cortex/agents:run\n認証: SiSセッショントークン\nAgent: DMM_GAMES_AI_AGENT", BG_DARK, ACCENT_LIGHT),
    ("Agentが自動判断:\n・KPI質問 → Cortex Analyst\n・文書質問 → Cortex Search\n・複合質問 → 両ツール併用", BG_DARK, GREEN),
    ("回答表示", BG_CARD, WHITE),
]
for i, (text, bg, fc) in enumerate(main_flow):
    y = 1.7 + i * 1.2
    add_rounded_rect(slide, 0.6, y, 5.5, 1.0, fill_color=bg,
                     border_color=fc, text=text, font_size=10, font_color=fc)
    if i < len(main_flow) - 1:
        add_arrow_down(slide, 3.35, y + 1.0, 0.2)

# フォールバック経路（右）
add_textbox(slide, 6.8, 1.2, 5.5, 0.4, "フォールバック: COMPLETE関数",
            font_size=15, color=RED, bold=True)

fb_flow = [
    ("Agent API失敗\n(ネットワークエラー/タイムアウト)", BG_CARD, RED),
    ("SQL集計: タイトル別KPIサマリ取得\n(DAU / 売上 / ARPPU)", BG_DARK, ORANGE),
    ("COMPLETE('claude-4-sonnet', prompt)\n経営戦略AIアドバイザーとして回答\n5段階ガイドライン + 制限告知", BG_DARK, ACCENT_LIGHT),
    ("回答表示\n(Agent利用不可の旨を透明に告知)", BG_CARD, WHITE),
]
for i, (text, bg, fc) in enumerate(fb_flow):
    y = 1.7 + i * 1.2
    add_rounded_rect(slide, 6.8, y, 5.5, 1.0, fill_color=bg,
                     border_color=fc, text=text, font_size=10, font_color=fc)
    if i < len(fb_flow) - 1:
        add_arrow_down(slide, 9.55, y + 1.0, 0.2)

# コード例
add_code_block(slide, 0.6, 6.4, 12.2, 0.9,
               'token = session.connection.rest.token                        # SiSセッションの認証トークン流用\n'
               'api_url = f"https://{host}.snowflakecomputing.com/api/v2/cortex/agents:run"\n'
               'payload = {"model":"claude-4-sonnet", "agent":"EXNOA_DEMO.AGENTS.DMM_GAMES_AI_AGENT", ...}',
               font_size=9)


# ================================================================
# Slide 8: Cortex Agent の仕組み
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "Cortex Agent（Snowflake Intelligence）の内部構造")

# Agentボックス
add_rounded_rect(slide, 0.8, 1.3, 11.7, 3.5, fill_color=BG_CARD,
                 border_color=ACCENT_BLUE)
add_textbox(slide, 1.0, 1.4, 5, 0.35, "DMM_GAMES_AI_AGENT",
            font_size=14, color=ACCENT_LIGHT, bold=True)

# Orchestration
add_rounded_rect(slide, 1.2, 1.9, 3.5, 0.7, fill_color=BG_DARK,
                 border_color=GRAY,
                 text="Orchestration Model: auto\n(Snowflakeが最適モデルを自動選択)",
                 font_size=10, font_color=GRAY)

# Instructions
add_rounded_rect(slide, 5.0, 1.9, 7.2, 0.7, fill_color=BG_DARK,
                 border_color=GRAY,
                 text="Instructions: 日本語回答 / ビジネス示唆含む / 金額は万円・億円単位\nSample Questions: 5つのサンプル質問で誘導",
                 font_size=10, font_color=GRAY)

# Tool 1
add_rounded_rect(slide, 1.2, 2.9, 5.0, 1.5, fill_color=BG_DARK,
                 border_color=GREEN,
                 text="Tool: GameKPIAnalyst\ntype: cortex_analyst_text_to_sql\n\n自然言語 → SQL変換\nSemantic View参照で正確なクエリ生成",
                 font_size=10, font_color=GREEN)

# Tool 2
add_rounded_rect(slide, 6.5, 2.9, 5.7, 1.5, fill_color=BG_DARK,
                 border_color=ORANGE,
                 text="Tool: EXNOAKnowledgeSearch\ntype: cortex_search\n\nPDF文書のセマンティック検索\n事業報告書・マーケ戦略・AI戦略文書",
                 font_size=10, font_color=ORANGE)

# 下段: リソース
add_arrow_down(slide, 3.7, 4.4, 0.4)
add_arrow_down(slide, 9.35, 4.4, 0.4)

add_rounded_rect(slide, 1.0, 5.0, 5.5, 1.5, fill_color=BG_DARK,
                 border_color=GREEN,
                 text="Semantic View: GAME_KPI_ANALYTICS\n\n6 テーブル / 18 ファクト\n19 ディメンション / 17 メトリクス\n全日本語synonym対応",
                 font_size=10, font_color=GREEN)

add_rounded_rect(slide, 6.8, 5.0, 5.5, 1.5, fill_color=BG_DARK,
                 border_color=ORANGE,
                 text="Cortex Search: EXNOA_KNOWLEDGE_SEARCH\n\n17チャンク (PDF文書)\nテキスト抽出→チャンク分割→ベクトル化\nセマンティック類似度検索",
                 font_size=10, font_color=ORANGE)

# クエリ変換例
add_rounded_rect(slide, 0.8, 6.7, 11.7, 0.6, fill_color=BG_CODE,
                 border_color=RGBColor(0x33, 0x41, 0x55),
                 text='例: 「刀剣乱舞の先月の売上は？」→ Analyst → SELECT SUM(REVENUE) FROM DAILY_METRICS m JOIN GAME_TITLES g ... WHERE GAME_NAME = \'刀剣乱舞ONLINE\'',
                 font_size=9, font_color=RGBColor(0xa5, 0xf3, 0xfc))


# ================================================================
# Slide 9: Semantic View 定義詳細
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "Semantic View 定義詳細 — Cortex Analyst の意味辞書")

# 説明
add_textbox(slide, 0.6, 1.2, 12, 0.5,
            "Semantic Viewは自然言語→SQL変換の精度を高めるメタデータ定義。日本語はsynonymsに格納し、Cortex Analystが日本語質問を理解可能にする。",
            font_size=13, color=GRAY)

# 4セクション
sections = [
    ("tables (6)", "GAME_TITLES\nDAILY_METRICS\nAD_CAMPAIGNS\nAD_BANNERS\nBANNER_DELIVERY\nUSER_REVIEWS",
     "各テーブルに日本語\nsynonyms を定義\n例: 'ゲームタイトル',\n'日次KPI' 等", ACCENT_LIGHT),
    ("facts (18)", "DAU, MAU, NEW_USERS\nCHURNED_USERS\nPAYING_USERS, REVENUE\nARPU, ARPPU\nIMPRESSIONS, CLICKS\nCTR, CVR, CPA ...",
     "数値カラムの定義\nsynonyms例:\n'日次アクティブユーザー'\n'売上', '課金単価'", GREEN),
    ("dimensions (19)", "GAME_NAME, GENRE\nPLATFORM, STATUS\nMETRIC_DATE\nCAMPAIGN_NAME\nBANNER_NAME\nDESIGN_STYLE ...",
     "分析軸カラムの定義\nsynonyms例:\n'ゲーム名', 'ジャンル'\n'計測日', '訴求タイプ'", ORANGE),
    ("metrics (17)", "SUM(DAU) → TOTAL_DAU\nAVG(ARPU) → AVG_ARPU\nSUM(REVENUE)\nAVG(CTR), AVG(CVR)\nCOUNT(REVIEW_ID)\n...",
     "集計式の事前定義\nsynonyms例:\n'合計DAU', '平均ARPU'\n'合計売上', '平均CPA'", PURPLE),
]
for i, (title, content, note, color) in enumerate(sections):
    x = 0.5 + i * 3.15
    add_rounded_rect(slide, x, 1.8, 3.0, 0.6, fill_color=BG_DARK,
                     border_color=color, text=title, font_size=13,
                     font_color=color, bold=True)
    add_rounded_rect(slide, x, 2.5, 3.0, 2.3, fill_color=BG_CARD,
                     border_color=RGBColor(0x33, 0x41, 0x55),
                     text=content, font_size=9, font_color=LIGHT_GRAY)
    add_rounded_rect(slide, x, 4.9, 3.0, 1.7, fill_color=BG_DARK,
                     border_color=RGBColor(0x33, 0x41, 0x55),
                     text=note, font_size=9, font_color=GRAY)

# DDLパターン
add_code_block(slide, 0.5, 6.8, 12.3, 0.5,
               "CREATE OR REPLACE SEMANTIC VIEW ... tables(...) facts(...) dimensions(...) metrics(...);  -- セクション順序は固定",
               font_size=9)


# ================================================================
# Slide 10: 共通技術パターン
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "共通技術パターン・注意点")

# パターン1: COMPLETE呼び出し
add_rounded_rect(slide, 0.5, 1.3, 6.0, 2.6, fill_color=BG_CARD,
                 border_color=ACCENT_LIGHT)
add_textbox(slide, 0.7, 1.35, 5, 0.35, "1. COMPLETE関数の呼び出しパターン",
            font_size=13, color=ACCENT_LIGHT, bold=True)
add_code_block(slide, 0.7, 1.8, 5.6, 1.9,
               "# 全Tab共通パターン\n"
               "prompt = f\"\"\"ロール設定...\n"
               "入力データ: {data}\n"
               "質問: {question}\n"
               "分析フレームワーク...\"\"\"\n\n"
               "SELECT SNOWFLAKE.CORTEX.COMPLETE(\n"
               "  'claude-4-sonnet',    -- モデル名\n"
               "  '{prompt}'            -- プロンプト(2引数のみ)\n"
               ") AS answer",
               font_size=8)

# パターン2: 日付範囲処理
add_rounded_rect(slide, 6.8, 1.3, 6.0, 2.6, fill_color=BG_CARD,
                 border_color=ORANGE)
add_textbox(slide, 7.0, 1.35, 5, 0.35, "2. 日付範囲の処理",
            font_size=13, color=ORANGE, bold=True)
add_code_block(slide, 7.0, 1.8, 5.6, 1.9,
               "-- NG: データ範囲外になる\n"
               "WHERE date >= DATEADD('month',\n"
               "  -3, CURRENT_DATE())  -- 2026年!\n\n"
               "-- OK: データ最終日を基準\n"
               "WHERE date >= DATEADD('month',\n"
               "  -3, (SELECT MAX(METRIC_DATE)\n"
               "       FROM DAILY_METRICS))\n"
               "-- データ終端: 2024-12-31",
               font_size=8)

# パターン3: キャッシュ
add_rounded_rect(slide, 0.5, 4.2, 6.0, 1.5, fill_color=BG_CARD,
                 border_color=GREEN)
add_textbox(slide, 0.7, 4.25, 5, 0.35, "3. キャッシュ戦略",
            font_size=13, color=GREEN, bold=True)
add_code_block(slide, 0.7, 4.7, 5.6, 0.8,
               "@st.cache_data(ttl=300)  # 5分間\n"
               "def run_query(sql):\n"
               "    return session.sql(sql).to_pandas()\n"
               "# 全SQLクエリがこの関数を経由",
               font_size=8)

# パターン4: レスポンスパース
add_rounded_rect(slide, 6.8, 4.2, 6.0, 1.5, fill_color=BG_CARD,
                 border_color=PURPLE)
add_textbox(slide, 7.0, 4.25, 5, 0.35, "4. COMPLETEレスポンスのパース",
            font_size=13, color=PURPLE, bold=True)
add_code_block(slide, 7.0, 4.7, 5.6, 0.8,
               "raw = result.iloc[0]['ANSWER']\n"
               "try:  # JSON形式の場合\n"
               "    answer = json.loads(raw)\\\n"
               "      ['choices'][0]['messages']\n"
               "except:  # プレーンテキストの場合\n"
               "    answer = raw",
               font_size=8)

# ファイル構成
add_rounded_rect(slide, 0.5, 6.0, 12.3, 1.2, fill_color=BG_DARK,
                 border_color=RGBColor(0x33, 0x41, 0x55))
add_textbox(slide, 0.7, 6.05, 3, 0.3, "ファイル構成",
            font_size=12, color=WHITE, bold=True)
files_text = [
    {"text": "streamlit/dmm_games_analytics.py   — メインSiSアプリ (982行, 5タブ全機能)", "size": 10, "color": ACCENT_LIGHT},
    {"text": "streamlit/environment.yml           — 依存関係 (streamlit/plotly/pandas/requests)", "size": 10, "color": GRAY},
    {"text": "setup/04_cortex_setup.sql           — Semantic View + Agent DDL (164行)", "size": 10, "color": GRAY},
    {"text": "pdfs/                               — Cortex Search用PDF文書", "size": 10, "color": GRAY},
]
add_multiline_textbox(slide, 0.7, 6.35, 11.8, 0.8, files_text, font_name=FONT_CODE)


# ================================================================
# Slide 11: データモデル ER図
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "データモデル — テーブル関係図 (ER Diagram)")

# --- テーブル定義 ---
# 各テーブルの位置・サイズ・カラム情報

# ===== GAME_TITLES (中央上 — マスタ) =====
GT_X, GT_Y, GT_W, GT_H = 4.8, 1.2, 3.8, 3.0
add_rounded_rect(slide, GT_X, GT_Y, GT_W, 0.5, fill_color=ACCENT_BLUE,
                 border_color=ACCENT_BLUE,
                 text="GAME_TITLES（ゲームマスタ）", font_size=11,
                 font_color=WHITE, bold=True)
gt_cols = [
    {"text": "PK  GAME_ID              NUMBER", "size": 9, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "    GAME_NAME             VARCHAR(200)", "size": 9, "color": LIGHT_GRAY, "font": FONT_CODE},
    {"text": "    GENRE                 VARCHAR(50)", "size": 9, "color": GRAY, "font": FONT_CODE},
    {"text": "    PLATFORM              VARCHAR(80)", "size": 9, "color": GRAY, "font": FONT_CODE},
    {"text": "    RELEASE_DATE          DATE", "size": 9, "color": GRAY, "font": FONT_CODE},
    {"text": "    PUBLISHER_TYPE        VARCHAR(50)", "size": 9, "color": GRAY, "font": FONT_CODE},
    {"text": "    DEVELOPER             VARCHAR(200)", "size": 9, "color": GRAY, "font": FONT_CODE},
    {"text": "    STATUS                VARCHAR(20)", "size": 9, "color": GRAY, "font": FONT_CODE},
]
add_rounded_rect(slide, GT_X, GT_Y + 0.5, GT_W, GT_H - 0.5,
                 fill_color=BG_CARD, border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, GT_X + 0.1, GT_Y + 0.55, GT_W - 0.2, GT_H - 0.6, gt_cols)

# ===== DAILY_METRICS (左下) =====
DM_X, DM_Y, DM_W, DM_H = 0.3, 4.6, 3.6, 2.7
add_rounded_rect(slide, DM_X, DM_Y, DM_W, 0.5, fill_color=GREEN,
                 border_color=GREEN,
                 text="DAILY_METRICS（日次KPI）", font_size=11,
                 font_color=BG_DARK, bold=True)
dm_cols = [
    {"text": "PK  METRIC_ID        NUMBER", "size": 8, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "FK  GAME_ID          NUMBER", "size": 8, "color": GREEN, "bold": True, "font": FONT_CODE},
    {"text": "    METRIC_DATE       DATE", "size": 8, "color": LIGHT_GRAY, "font": FONT_CODE},
    {"text": "    DAU / MAU         NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    NEW_USERS         NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CHURNED_USERS     NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    PAYING_USERS      NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    REVENUE / ARPU    NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    ARPPU             NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
]
add_rounded_rect(slide, DM_X, DM_Y + 0.5, DM_W, DM_H - 0.5,
                 fill_color=BG_CARD, border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, DM_X + 0.1, DM_Y + 0.55, DM_W - 0.2, DM_H - 0.6, dm_cols)

# ===== USER_REVIEWS (左上) =====
UR_X, UR_Y, UR_W, UR_H = 0.3, 1.2, 3.6, 2.5
add_rounded_rect(slide, UR_X, UR_Y, UR_W, 0.5, fill_color=PURPLE,
                 border_color=PURPLE,
                 text="USER_REVIEWS（レビュー）", font_size=11,
                 font_color=WHITE, bold=True)
ur_cols = [
    {"text": "PK  REVIEW_ID        NUMBER", "size": 8, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "FK  GAME_ID          NUMBER", "size": 8, "color": PURPLE, "bold": True, "font": FONT_CODE},
    {"text": "    REVIEW_DATE       DATE", "size": 8, "color": LIGHT_GRAY, "font": FONT_CODE},
    {"text": "    RATING            NUMBER(2,1)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    REVIEW_TEXT       VARCHAR(2000)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    PLATFORM          VARCHAR(20)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    HELPFUL_COUNT     NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
]
add_rounded_rect(slide, UR_X, UR_Y + 0.5, UR_W, UR_H - 0.5,
                 fill_color=BG_CARD, border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, UR_X + 0.1, UR_Y + 0.55, UR_W - 0.2, UR_H - 0.6, ur_cols)

# ===== AD_CAMPAIGNS (右上) =====
AC_X, AC_Y, AC_W, AC_H = 9.4, 1.2, 3.6, 2.7
add_rounded_rect(slide, AC_X, AC_Y, AC_W, 0.5, fill_color=ORANGE,
                 border_color=ORANGE,
                 text="AD_CAMPAIGNS（キャンペーン）", font_size=10,
                 font_color=BG_DARK, bold=True)
ac_cols = [
    {"text": "PK  CAMPAIGN_ID      NUMBER", "size": 8, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "FK  GAME_ID          NUMBER", "size": 8, "color": ORANGE, "bold": True, "font": FONT_CODE},
    {"text": "    CAMPAIGN_NAME     VARCHAR(200)", "size": 8, "color": LIGHT_GRAY, "font": FONT_CODE},
    {"text": "    START_DATE        DATE", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    END_DATE          DATE", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    BUDGET            NUMBER(12,2)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CAMPAIGN_TYPE     VARCHAR(50)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CHANNEL           VARCHAR(100)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    STATUS            VARCHAR(20)", "size": 8, "color": GRAY, "font": FONT_CODE},
]
add_rounded_rect(slide, AC_X, AC_Y + 0.5, AC_W, AC_H - 0.5,
                 fill_color=BG_CARD, border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, AC_X + 0.1, AC_Y + 0.55, AC_W - 0.2, AC_H - 0.6, ac_cols)

# ===== AD_BANNERS (右中) =====
AB_X, AB_Y, AB_W, AB_H = 9.4, 4.2, 3.6, 2.7
add_rounded_rect(slide, AB_X, AB_Y, AB_W, 0.5, fill_color=RED,
                 border_color=RED,
                 text="AD_BANNERS（バナー広告）", font_size=11,
                 font_color=WHITE, bold=True)
ab_cols = [
    {"text": "PK  BANNER_ID        NUMBER", "size": 8, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "FK  CAMPAIGN_ID      NUMBER", "size": 8, "color": RED, "bold": True, "font": FONT_CODE},
    {"text": "    BANNER_NAME       VARCHAR(200)", "size": 8, "color": LIGHT_GRAY, "font": FONT_CODE},
    {"text": "    BANNER_SIZE       VARCHAR(20)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CREATIVE_TYPE     VARCHAR(50)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    HEADLINE_TEXT     VARCHAR(500)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    DESIGN_STYLE      VARCHAR(50)", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    APPEAL_TYPE       VARCHAR(50)", "size": 8, "color": GRAY, "font": FONT_CODE},
]
add_rounded_rect(slide, AB_X, AB_Y + 0.5, AB_W, AB_H - 0.5,
                 fill_color=BG_CARD, border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, AB_X + 0.1, AB_Y + 0.55, AB_W - 0.2, AB_H - 0.6, ab_cols)

# ===== BANNER_DELIVERY (中央下) =====
BD_X, BD_Y, BD_W, BD_H = 4.8, 4.6, 3.8, 2.7
add_rounded_rect(slide, BD_X, BD_Y, BD_W, 0.5, fill_color=ACCENT_LIGHT,
                 border_color=ACCENT_LIGHT,
                 text="BANNER_DELIVERY（配信実績）", font_size=11,
                 font_color=BG_DARK, bold=True)
bd_cols = [
    {"text": "PK  DELIVERY_ID      NUMBER", "size": 8, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "FK  BANNER_ID        NUMBER", "size": 8, "color": ACCENT_LIGHT, "bold": True, "font": FONT_CODE},
    {"text": "    DELIVERY_DATE     DATE", "size": 8, "color": LIGHT_GRAY, "font": FONT_CODE},
    {"text": "    IMPRESSIONS       NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CLICKS            NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CONVERSIONS       NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    SPEND / CTR       NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
    {"text": "    CVR / CPA         NUMBER", "size": 8, "color": GRAY, "font": FONT_CODE},
]
add_rounded_rect(slide, BD_X, BD_Y + 0.5, BD_W, BD_H - 0.5,
                 fill_color=BG_CARD, border_color=RGBColor(0x33, 0x41, 0x55))
add_multiline_textbox(slide, BD_X + 0.1, BD_Y + 0.55, BD_W - 0.2, BD_H - 0.6, bd_cols)

# --- リレーション線（矢印で表現） ---
# GAME_TITLES → DAILY_METRICS  (GAME_ID)
add_rounded_rect(slide, 3.95, 2.5, 0.85, 0.35, fill_color=BG_DARK,
                 border_color=GREEN,
                 text="GAME_ID", font_size=8, font_color=GREEN)
# 左矢印
add_arrow_right(slide, 3.55, 2.67, 0.4)
# 下矢印: GAME_TITLES左端 → DAILY_METRICS
shape = slide.shapes.add_shape(
    MSO_SHAPE.DOWN_ARROW,
    Inches(2.1), Inches(3.75), Inches(0.24), Inches(0.85)
)
shape.fill.solid()
shape.fill.fore_color.rgb = GREEN
shape.line.fill.background()

# GAME_TITLES → USER_REVIEWS  (GAME_ID)
add_rounded_rect(slide, 3.95, 1.8, 0.85, 0.35, fill_color=BG_DARK,
                 border_color=PURPLE,
                 text="GAME_ID", font_size=8, font_color=PURPLE)
add_arrow_right(slide, 3.55, 1.97, 0.4)

# GAME_TITLES → AD_CAMPAIGNS  (GAME_ID)
add_rounded_rect(slide, 8.6, 2.0, 0.85, 0.35, fill_color=BG_DARK,
                 border_color=ORANGE,
                 text="GAME_ID", font_size=8, font_color=ORANGE)
# 左矢印(逆向き: GAME_TITLES右端→AD_CAMPAIGNS)
shape = slide.shapes.add_shape(
    MSO_SHAPE.RIGHT_ARROW,
    Inches(8.15), Inches(2.05), Inches(0.45), Inches(0.24)
)
shape.fill.solid()
shape.fill.fore_color.rgb = ORANGE
shape.line.fill.background()

# AD_CAMPAIGNS → AD_BANNERS  (CAMPAIGN_ID)
shape = slide.shapes.add_shape(
    MSO_SHAPE.DOWN_ARROW,
    Inches(11.08), Inches(3.9), Inches(0.24), Inches(0.3)
)
shape.fill.solid()
shape.fill.fore_color.rgb = RED
shape.line.fill.background()
add_rounded_rect(slide, 10.5, 3.9, 1.1, 0.3, fill_color=BG_DARK,
                 border_color=RED,
                 text="CAMPAIGN_ID", font_size=7, font_color=RED)

# AD_BANNERS → BANNER_DELIVERY  (BANNER_ID)
add_rounded_rect(slide, 8.6, 5.2, 0.85, 0.35, fill_color=BG_DARK,
                 border_color=ACCENT_LIGHT,
                 text="BANNER_ID", font_size=8, font_color=ACCENT_LIGHT)
shape = slide.shapes.add_shape(
    MSO_SHAPE.RIGHT_ARROW,
    Inches(8.55), Inches(5.27), Inches(-0.01), Inches(0.24)
)
shape.fill.solid()
shape.fill.fore_color.rgb = ACCENT_LIGHT
shape.line.fill.background()
# 左向き矢印の代替: BANNER_DELIVERY右端→AD_BANNERS
shape = slide.shapes.add_shape(
    MSO_SHAPE.LEFT_ARROW,
    Inches(8.55), Inches(5.25), Inches(0.45), Inches(0.24)
)
shape.fill.solid()
shape.fill.fore_color.rgb = ACCENT_LIGHT
shape.line.fill.background()

# --- 凡例 ---
add_rounded_rect(slide, 4.8, 7.3, 3.8, 0.15, fill_color=BG_DARK)
add_textbox(slide, 0.3, 7.15, 12.7, 0.35,
            "PK = Primary Key  /  FK = Foreign Key  /  矢印: 1対多のリレーション (親→子)  /  全テーブル: EXNOA_DEMO.DMM_GAMES スキーマ",
            font_size=9, color=GRAY, alignment=PP_ALIGN.CENTER)


# ================================================================
# 保存
# ================================================================
output_path = "/Users/kfukamori/exnoa_demo/AI機能ロジック解説.pptx"
prs.save(output_path)
print(f"PowerPoint saved: {output_path}")
print(f"Total slides: {len(prs.slides)}")
