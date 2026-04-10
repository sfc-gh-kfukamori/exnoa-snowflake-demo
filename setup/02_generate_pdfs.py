#!/usr/bin/env python3
"""
EXNOA / DMM GAMES デモ用 PDFダミードキュメント生成スクリプト
5本のPDFを /Users/kfukamori/exnoa_demo/pdfs/ に生成します

必要ライブラリ: pip install fpdf2
"""

from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os
import urllib.request

OUTPUT_DIR = "/Users/kfukamori/exnoa_demo/pdfs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---- 日本語フォント設定 ----
# NotoSansJP フォントをダウンロード（なければ英語フォールバック）
FONT_PATH = "/Users/kfukamori/exnoa_demo/NotoSansJP-Regular.ttf"
FONT_BOLD_PATH = "/Users/kfukamori/exnoa_demo/NotoSansJP-Bold.ttf"

FONT_URL = "https://github.com/googlefonts/noto-cjk/raw/main/Sans/SubsetOTF/JP/NotoSansJP-Regular.otf"
FONT_BOLD_URL = "https://github.com/googlefonts/noto-cjk/raw/main/Sans/SubsetOTF/JP/NotoSansJP-Bold.otf"

# ---- PDF ヘルパークラス ----
class JapanesePDF(FPDF):
    def __init__(self, font_path, font_bold_path):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.font_path = font_path
        self.font_bold_path = font_bold_path
        self.add_font("NotoSans", "", font_path)
        self.add_font("NotoSans", "B", font_bold_path)
        self.set_margins(20, 20, 20)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        if self.page_no() > 0:
            self.set_font("NotoSans", "", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 5, "EXNOA LLC / DMM GAMES  |  CONFIDENTIAL", align="R",
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("NotoSans", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 5, f"- {self.page_no()} -", align="C")

    def cover_page(self, title, subtitle, date_str, doc_no):
        self.add_page()
        # 背景カラーバー
        self.set_fill_color(15, 23, 42)
        self.rect(0, 0, 210, 80, style="F")
        # ロゴエリア
        self.set_y(18)
        self.set_font("NotoSans", "B", 20)
        self.set_text_color(255, 255, 255)
        self.cell(0, 12, "EXNOA LLC / DMM GAMES", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("NotoSans", "", 10)
        self.set_text_color(100, 180, 255)
        self.cell(0, 8, "Powered by Snowflake", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        # タイトル
        self.set_y(95)
        self.set_font("NotoSans", "B", 18)
        self.set_text_color(15, 23, 42)
        self.multi_cell(0, 12, title, align="C")
        self.ln(4)
        self.set_font("NotoSans", "", 13)
        self.set_text_color(60, 80, 120)
        self.multi_cell(0, 9, subtitle, align="C")
        self.ln(12)
        self.set_font("NotoSans", "", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 7, f"文書番号: {doc_no}　　発行日: {date_str}　　取扱区分: 社外秘", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def section_title(self, text, level=1):
        self.ln(4)
        if level == 1:
            self.set_font("NotoSans", "B", 14)
            self.set_fill_color(15, 23, 42)
            self.set_text_color(255, 255, 255)
            self.cell(0, 10, f"  {text}", fill=True,
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        elif level == 2:
            self.set_font("NotoSans", "B", 12)
            self.set_text_color(15, 23, 42)
            self.set_fill_color(230, 240, 255)
            self.cell(0, 8, f"  ▶ {text}", fill=True,
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        else:
            self.set_font("NotoSans", "B", 11)
            self.set_text_color(40, 60, 120)
            self.cell(0, 7, f"    ■ {text}",
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)

    def body_text(self, text, indent=0):
        self.set_font("NotoSans", "", 10)
        self.set_text_color(40, 40, 40)
        self.set_x(self.l_margin + indent)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def bullet(self, text, indent=8):
        self.set_font("NotoSans", "", 10)
        self.set_text_color(40, 40, 40)
        self.set_x(self.l_margin + indent)
        self.multi_cell(0, 6, f"• {text}")

    def kpi_row(self, label, value, change=""):
        self.set_font("NotoSans", "", 10)
        self.set_text_color(40, 40, 40)
        self.cell(70, 7, label)
        self.set_font("NotoSans", "B", 10)
        self.cell(50, 7, value)
        if change:
            color = (0, 160, 80) if change.startswith("+") else (200, 30, 30)
            self.set_text_color(*color)
            self.cell(40, 7, change)
            self.set_text_color(40, 40, 40)
        self.ln()

    def table_header(self, cols):
        self.set_font("NotoSans", "B", 9)
        self.set_fill_color(15, 23, 42)
        self.set_text_color(255, 255, 255)
        for col, w in cols:
            self.cell(w, 7, col, fill=True)
        self.ln()

    def table_row(self, values, widths, alt=False):
        self.set_font("NotoSans", "", 9)
        self.set_text_color(40, 40, 40)
        if alt:
            self.set_fill_color(245, 248, 255)
        else:
            self.set_fill_color(255, 255, 255)
        for val, w in zip(values, widths):
            self.cell(w, 6, str(val), fill=True)
        self.ln()


def download_fonts():
    """NotoSansJP フォントをダウンロード"""
    import urllib.request
    font_dir = "/Users/kfukamori/exnoa_demo"

    # Regular
    reg_path = f"{font_dir}/NotoSansJP-Regular.otf"
    bold_path = f"{font_dir}/NotoSansJP-Bold.otf"

    if not os.path.exists(reg_path):
        print("NotoSansJP-Regular をダウンロード中...")
        urllib.request.urlretrieve(
            "https://github.com/googlefonts/noto-cjk/raw/main/Sans/SubsetOTF/JP/NotoSansJP-Regular.otf",
            reg_path
        )
    if not os.path.exists(bold_path):
        print("NotoSansJP-Bold をダウンロード中...")
        urllib.request.urlretrieve(
            "https://github.com/googlefonts/noto-cjk/raw/main/Sans/SubsetOTF/JP/NotoSansJP-Bold.otf",
            bold_path
        )
    return reg_path, bold_path


# ================================================================
# PDF 1: EXNOA年次事業報告書 2024
# ================================================================
def create_annual_report(reg, bold):
    pdf = JapanesePDF(reg, bold)
    pdf.cover_page(
        "EXNOA年次事業報告書 2024",
        "〜国内最大級ゲームプラットフォームの現状と未来戦略〜",
        "2024年4月発行",
        "EXNOA-AR-2024-001"
    )

    # ---- 1. 会社概要 ----
    pdf.add_page()
    pdf.section_title("1. 会社概要・事業環境")
    pdf.body_text(
        "合同会社EXNOA（以下「当社」）は、国内最大級のオンラインゲームプラットフォーム「DMM GAMES」を"
        "運営するDMMグループの中核企業です。2017年の設立以降、急速な成長を遂げ、現在は"
        "プラットフォーム事業・パブリッシング事業・コンテンツ事業・海外事業・投資事業の5つの"
        "事業を柱として展開しています。"
    )
    pdf.section_title("事業KPIサマリー（2023年度）", level=2)
    pdf.kpi_row("プラットフォーム売上高", "796億円", "+8.2%")
    pdf.kpi_row("登録会員数", "3,567万人", "+12.1%")
    pdf.kpi_row("配信タイトル数", "252本", "+18本")
    pdf.kpi_row("自社パブリッシングタイトル", "36本", "+4本")
    pdf.kpi_row("1人あたり平均プレイ本数", "4.2本", "+0.3本")
    pdf.kpi_row("プラットフォームDAU", "約100万人以上", "")

    pdf.section_title("2. プラットフォーム事業の詳細", level=1)
    pdf.body_text(
        "DMM GAMESプラットフォームは、PCブラウザゲームを主軸に、スマートフォンアプリ、"
        "ダウンロードゲームまで幅広いゲームジャンルを網羅するワンストップゲームプラットフォームです。"
        "競合他社が多数存在する中、当プラットフォームの最大の特徴は「二次元コンテンツへの"
        "熱量が高いユーザーベース」にあります。"
    )
    pdf.section_title("ユーザー属性", level=2)
    pdf.bullet("年齢層: 30代〜40代がボリュームゾーン（業界平均より高め）")
    pdf.bullet("性別: 男性約80%、女性約20%（タイトルにより異なる）")
    pdf.bullet("課金率: プラットフォーム平均3.5〜5.2%（タイトルにより差異あり）")
    pdf.bullet("ユーザーエンゲージメント: 1人あたり平均4.2本をプレイ")
    pdf.bullet("他DMMサービス利用率: 50%以上のユーザーがDMMの複数サービスを利用")
    pdf.bullet("平均ゲーム継続期間: 3年以上（業界平均の約2倍）")
    pdf.ln(3)

    pdf.section_title("3. 売上トレンド分析", level=1)
    pdf.body_text(
        "2023年度の総売上高796億円は前年比8.2%増と、堅調な成長を続けています。"
        "特にスマートフォン経由の売上比率が拡大し、マルチデバイス対応タイトルの"
        "重要性が増しています。主要KPIの四半期推移を以下に示します。"
    )
    pdf.section_title("四半期別売上推移（2023年度）", level=2)
    cols = [("四半期", 40), ("売上高（億円）", 50), ("前年比", 40), ("主要トピック", 40)]
    widths = [40, 50, 40, 40]
    pdf.table_header(cols)
    rows = [
        ("Q1（4-6月）", "186億円", "+6.2%", "春イベント好調"),
        ("Q2（7-9月）", "198億円", "+7.8%", "夏イベント・新作投入"),
        ("Q3（10-12月）", "210億円", "+9.1%", "秋冬シーズン最高益"),
        ("Q4（1-3月）", "202億円", "+9.7%", "周年記念・年度末"),
    ]
    for i, row in enumerate(rows):
        pdf.table_row(row, widths, alt=(i % 2 == 1))

    pdf.section_title("4. データ活用・テクノロジー戦略", level=1)
    pdf.body_text(
        "当社は、2024年度よりデータドリブン経営の更なる強化を戦略の最重要課題に位置づけています。"
        "膨大なユーザー行動データを活用し、ゲームの品質向上・マーケティング最適化・"
        "ユーザーリテンション施策の精度向上を図ります。"
    )
    pdf.section_title("重点取り組み", level=2)
    pdf.bullet("リアルタイムKPIモニタリング基盤の刷新（クラウドDWH活用）")
    pdf.bullet("AIを活用したユーザーチャーン予測モデルの導入")
    pdf.bullet("広告クリエイティブの効果予測AIの実用化")
    pdf.bullet("パーソナライズされたゲーム推薦エンジンの開発")
    pdf.bullet("自然言語でのデータ問い合わせ（Text-to-SQL）環境の構築")
    pdf.bullet("非構造化データ（レビュー・CSログ）のAI分析強化")
    pdf.ln(3)
    pdf.body_text(
        "特に、データ分析のリアルタイム性と民主化（ビジネスサイドのメンバーが直接データを"
        "活用できる環境）の実現を優先事項として取り組んでいます。現状ではデータ分析に"
        "エンジニアリングリソースが多く費やされており、この課題の解決が急務となっています。"
    )

    pdf.output(f"{OUTPUT_DIR}/exnoa_annual_report_2024.pdf")
    print(f"✓ exnoa_annual_report_2024.pdf 生成完了")


# ================================================================
# PDF 2: DMM GAMESマーケティング戦略2025
# ================================================================
def create_marketing_strategy(reg, bold):
    pdf = JapanesePDF(reg, bold)
    pdf.cover_page(
        "DMM GAMES マーケティング戦略2025",
        "〜データドリブンマーケティングによる新規獲得・リテンション最大化〜",
        "2025年1月策定",
        "EXNOA-MKT-2025-001"
    )

    pdf.add_page()
    pdf.section_title("1. 戦略概要")
    pdf.body_text(
        "2025年のDMM GAMESマーケティング戦略は、「データドリブンによるROI最大化」を"
        "中核に据えています。3,567万人の会員基盤を活かしつつ、AIを活用した精度の高い"
        "ユーザー獲得・リテンション施策を展開します。"
    )
    pdf.section_title("戦略の3本柱", level=2)
    pdf.bullet("新規ユーザー獲得: ターゲティング精度向上によるCPI削減（目標: 前年比-15%）")
    pdf.bullet("既存ユーザーリテンション: AI離脱予測による先手打ち施策（目標: 継続率+5pt）")
    pdf.bullet("ARPPU向上: 課金ユーザーのセグメント別最適化（目標: ARPPU+8%）")

    pdf.section_title("2. ユーザー獲得戦略")
    pdf.body_text(
        "DMM GAMESのユーザー獲得において、最も効果的なチャネルはデジタル広告（SNS・動画）です。"
        "特にTwitter/X・YouTubeでの広告投資ROIが高く、二次元コンテンツファンへの"
        "精密なターゲティングが可能です。"
    )
    pdf.section_title("チャネル別ROI比較（2024年実績）", level=2)
    cols = [("広告チャネル", 55), ("平均CPI（円）", 45), ("D30継続率", 35), ("ROI", 35)]
    widths = [55, 45, 35, 35]
    pdf.table_header(cols)
    rows = [
        ("Twitter/X ターゲティング", "¥320", "28.5%", "1.85"),
        ("YouTube 動画広告", "¥285", "31.2%", "2.12"),
        ("ニコニコ動画", "¥195", "35.8%", "2.68"),
        ("DMM GAMES内クロスセル", "¥85", "42.3%", "4.21"),
        ("Google Display Network", "¥420", "22.1%", "1.42"),
        ("Meta (Facebook/Instagram)", "¥380", "24.8%", "1.61"),
    ]
    for i, row in enumerate(rows):
        pdf.table_row(row, widths, alt=(i % 2 == 1))
    pdf.ln(3)
    pdf.body_text(
        "DMM GAMES内のクロスセル（既存ユーザーへの他タイトル推薦）が最もROIが高く、"
        "プラットフォームの強みを最大限に活かした戦略として今後さらに強化します。"
        "1ユーザーが平均4.2本をプレイするという実績は、クロスセル戦略の有効性を示しています。"
    )

    pdf.section_title("3. バナー広告クリエイティブ戦略")
    pdf.body_text(
        "2024年の配信実績を分析した結果、バナー広告のパフォーマンスはクリエイティブの"
        "種類・訴求内容・バナーサイズによって大きく異なることが判明しました。"
        "以下にデータ分析から得られた知見をまとめます。"
    )
    pdf.section_title("高パフォーマンスクリエイティブの特徴", level=2)
    pdf.bullet("アニメーションバナーは静止画比較でCTRが平均+23%高い")
    pdf.bullet("希少性訴求（限定・期間限定）のCVRが最も高い（平均CVR: 4.8%）")
    pdf.bullet("キャラクター訴求はCTRが高く（平均1.42%）ブランド認知向上に効果的")
    pdf.bullet("300x250サイズがインプレッション獲得と費用対効果のバランスが最良")
    pdf.bullet("CTA「今すぐ無料プレイ」は「詳細を見る」比較でCV率+18%高い")
    pdf.bullet("見出しに数字・期間を含めると直感的な理解を促しCTR向上に寄与")
    pdf.ln(3)

    pdf.section_title("4. リテンションマーケティング")
    pdf.body_text(
        "獲得したユーザーのリテンション（継続率）向上は、LTV最大化の鍵です。"
        "当社では機械学習を活用した離脱予測モデルを2024年Q3より本稼働させています。"
    )
    pdf.section_title("離脱予測モデルの効果（2024年Q4実績）", level=2)
    pdf.bullet("30日離脱予測精度: AUC 0.87（高精度）")
    pdf.bullet("先手打ちキャンペーン送付後の復帰率: 従来比+32%")
    pdf.bullet("離脱予防施策によるLTV改善: 1ユーザーあたり平均+¥3,200")
    pdf.bullet("AI推薦による関連タイトルへの誘導成功率: 18.5%")
    pdf.ln(3)
    pdf.body_text(
        "今後はより細粒度なセグメント分析（ゲームジャンル別・課金額別・プレイ頻度別）と"
        "リアルタイムへの介入施策の実装により、リテンション施策の精度をさらに高めます。"
        "また、ゲーム内行動データとマーケティングデータを統合した包括的なデータ基盤の"
        "構築が2025年の最優先テクノロジー課題です。"
    )

    pdf.output(f"{OUTPUT_DIR}/dmm_games_marketing_strategy_2025.pdf")
    print(f"✓ dmm_games_marketing_strategy_2025.pdf 生成完了")


# ================================================================
# PDF 3: 刀剣乱舞ONLINE タイトル分析レポート
# ================================================================
def create_touken_ranbu_report(reg, bold):
    pdf = JapanesePDF(reg, bold)
    pdf.cover_page(
        "刀剣乱舞ONLINE タイトル分析レポート",
        "〜10周年に向けたユーザー分析と成長戦略〜",
        "2024年10月作成",
        "EXNOA-TR-2024-003"
    )

    pdf.add_page()
    pdf.section_title("1. タイトル概要")
    pdf.body_text(
        "「刀剣乱舞ONLINE」（以下「刀剣乱舞」）は、2015年1月14日にDMM GAMESで"
        "サービスを開始した刀剣男士育成シミュレーションゲームです。日本刀を擬人化した"
        "「刀剣男士」たちを収集・育成し、歴史上の敵と戦う内容で、特に女性ユーザーから"
        "圧倒的な支持を受けています。"
    )
    pdf.section_title("タイトルKPI（2024年9月実績）", level=2)
    pdf.kpi_row("DAU", "約152,000人", "+2.3%（前月比）")
    pdf.kpi_row("MAU", "約658,000人", "+1.8%（前月比）")
    pdf.kpi_row("課金率（DAU比）", "3.9%", "-0.1pt（前月比）")
    pdf.kpi_row("ARPPU", "¥1,245", "+¥45（前月比）")
    pdf.kpi_row("Day30継続率", "38.5%", "+1.2pt（前年比）")
    pdf.kpi_row("累計登録ユーザー数", "約1,200万人", "")

    pdf.section_title("2. ユーザー属性分析")
    pdf.body_text(
        "刀剣乱舞のユーザー属性はDMM GAMESの他タイトルと大きく異なります。"
        "女性ユーザー比率が高く（推定35〜40%）、年齢層は25〜35歳が中心となっています。"
        "これはDMM GAMESプラットフォーム全体（男性80%、30〜40代中心）と比較して"
        "独自のユーザーセグメントを形成しており、他タイトルとのクロスセル機会が"
        "一般的なタイトルとは異なるアプローチを必要とします。"
    )
    pdf.section_title("ユーザーエンゲージメント指標", level=2)
    pdf.bullet("1日あたり平均プレイ時間: 45分（DMM GAMES平均: 28分）")
    pdf.bullet("1ユーザーあたり平均刀剣男士収集数: 87体")
    pdf.bullet("イベント参加率: 72%（高エンゲージメント）")
    pdf.bullet("ゲーム外コンテンツ（舞台・グッズ）購買率: 28%")
    pdf.bullet("SNS投稿率（プレイ後のSNS言及）: 推定15%以上")

    pdf.section_title("3. イベント施策の効果分析")
    pdf.body_text(
        "刀剣乱舞の売上の大部分はイベント期間中に集中しています。"
        "2024年の主要イベントとその効果を以下に示します。"
    )
    pdf.section_title("2024年主要イベント効果", level=2)
    cols = [("イベント名", 65), ("期間", 35), ("DAU増加率", 32), ("売上増加率", 32)]
    widths = [65, 35, 32, 32]
    pdf.table_header(cols)
    rows = [
        ("新刀剣男士「大般若長光」実装", "2024年1月", "+18.2%", "+42.5%"),
        ("9周年記念キャンペーン", "2024年1月", "+24.5%", "+58.3%"),
        ("桜イベント「花見陣」", "2024年4月", "+15.8%", "+31.2%"),
        ("夏イベント「盆の陣」", "2024年7月", "+22.1%", "+47.8%"),
        ("周年ライブ連動イベント", "2024年9月", "+31.5%", "+72.4%"),
        ("秋イベント「紅葉の遠征」", "2024年11月", "+16.3%", "+35.1%"),
    ]
    for i, row in enumerate(rows):
        pdf.table_row(row, widths, alt=(i % 2 == 1))
    pdf.ln(3)
    pdf.body_text(
        "特にイベント×リアルイベント（ライブ・舞台）連動施策において、オンライン売上の"
        "最大+72.4%増という顕著な効果が確認されました。メディアミックス展開が"
        "ゲーム売上に直接貢献するという、刀剣乱舞固有のエコシステムが実証されています。"
    )

    pdf.section_title("4. 2025年戦略方針")
    pdf.bullet("10周年記念大型キャンペーンの設計（2025年1月に向けた準備）")
    pdf.bullet("スマートフォン版UX改善による若年層・新規層の獲得強化")
    pdf.bullet("既存ユーザーのLTV最大化（限定コンテンツ・コレクション要素拡充）")
    pdf.bullet("リアルイベント（ライブ・舞台）との連動施策の更なる強化")
    pdf.bullet("AIを活用したパーソナライズ推薦による関連グッズ・コンテンツ誘導")

    pdf.output(f"{OUTPUT_DIR}/touken_ranbu_title_report.pdf")
    print(f"✓ touken_ranbu_title_report.pdf 生成完了")


# ================================================================
# PDF 4: 艦隊これくしょん 長期運営レポート
# ================================================================
def create_kancolle_report(reg, bold):
    pdf = JapanesePDF(reg, bold)
    pdf.cover_page(
        "艦隊これくしょん -艦これ- 長期運営レポート",
        "〜11年間の運営知見とロングテール型タイトルの価値最大化〜",
        "2024年9月作成",
        "EXNOA-KC-2024-004"
    )

    pdf.add_page()
    pdf.section_title("1. タイトル概要と長期運営の意義")
    pdf.body_text(
        "「艦隊これくしょん -艦これ-」（以下「艦これ」）は、2013年4月にDMM GAMESで"
        "サービスを開始した艦艇擬人化シミュレーションゲームです。サービス開始から11年以上が"
        "経過した現在も安定した運営を継続しており、DMM GAMESの歴史を象徴するタイトルです。"
        "ピーク時には日本のWeb上で最も話題になったゲームとして記録されており、"
        "その影響力は文化的な側面にまで及んでいます。"
    )
    pdf.section_title("長期運営KPIサマリー", level=2)
    pdf.kpi_row("サービス開始日", "2013年4月23日（11年運営）", "")
    pdf.kpi_row("累計登録ユーザー数", "約800万人以上", "")
    pdf.kpi_row("DAU（2024年現在）", "約78,000人", "")
    pdf.kpi_row("コアユーザー（週5日以上）比率", "58%", "")
    pdf.kpi_row("平均ゲーム継続年数", "6.2年", "")
    pdf.kpi_row("ユーザーコミュニティ規模", "50万人超（SNS総フォロワー）", "")

    pdf.section_title("2. ロングテール型タイトルの収益モデル")
    pdf.body_text(
        "艦これは「ロングテール型」の収益モデルを体現するタイトルです。新規ユーザー獲得は"
        "ピーク時と比較して減少しているものの、既存ユーザーの継続率・課金額は高水準を維持。"
        "ユーザーあたりLTVが非常に高いことが特徴です。"
    )
    pdf.section_title("ユーザーセグメント別課金分析", level=2)
    cols = [("セグメント", 55), ("ユーザー比率", 40), ("ARPPU（月次）", 40), ("月次寄与率", 30)]
    widths = [55, 40, 40, 30]
    pdf.table_header(cols)
    rows = [
        ("ヘビー課金（¥10,000/月以上）", "8.2%", "¥38,500", "52%"),
        ("ミドル課金（¥3,000-10,000）", "15.6%", "¥5,800", "30%"),
        ("ライト課金（¥3,000未満）", "4.2%", "¥1,200", "8%"),
        ("無課金アクティブ", "72.0%", "¥0", "10%（広告等）"),
    ]
    for i, row in enumerate(rows):
        pdf.table_row(row, widths, alt=(i % 2 == 1))
    pdf.ln(3)

    pdf.section_title("3. コミュニティ戦略の重要性")
    pdf.body_text(
        "艦これの長期運営を支える最大の要因は、強力なファンコミュニティの存在です。"
        "ユーザー生成コンテンツ（UGC）の豊富さがゲーム外でのブランド認知を維持し、"
        "新規ユーザーへの自然な口コミ効果を生み出しています。"
    )
    pdf.bullet("Pixiv投稿作品数: 累計220万作品超（国内ゲームIP最多クラス）")
    pdf.bullet("同人誌即売会（コミックマーケット等）での艦これ関連参加サークル数: 年間3,000以上")
    pdf.bullet("公式グッズ・コラボ商品展開: 累計500アイテム以上")
    pdf.bullet("公式Twitter/Xフォロワー: 約120万人（継続的な情報発信）")
    pdf.ln(3)

    pdf.section_title("4. データ分析課題と改善余地")
    pdf.body_text(
        "長期運営タイトルとして、データ活用の観点から以下の課題を認識しています。"
        "これらの課題解決に向け、データ基盤の刷新が急務です。"
    )
    pdf.bullet("ユーザー離脱のリアルタイム検知と自動施策発動システムの不在")
    pdf.bullet("イベント効果のリアルタイム分析・PDCAサイクルの高速化")
    pdf.bullet("課金セグメント別のパーソナライズ施策自動化")
    pdf.bullet("11年分の蓄積データを活用した需要予測モデルの構築")
    pdf.bullet("ユーザーレビュー・SNS投稿のAI感情分析によるブランド健全性モニタリング")

    pdf.output(f"{OUTPUT_DIR}/kancolle_operation_report.pdf")
    print(f"✓ kancolle_operation_report.pdf 生成完了")


# ================================================================
# PDF 5: EXNOA AI・データ活用戦略 2025
# ================================================================
def create_ai_data_strategy(reg, bold):
    pdf = JapanesePDF(reg, bold)
    pdf.cover_page(
        "EXNOA AI・データ活用戦略 2025",
        "〜AIとデータドリブン経営による次世代ゲームプラットフォームの実現〜",
        "2025年1月策定",
        "EXNOA-AI-2025-005"
    )

    pdf.add_page()
    pdf.section_title("1. 戦略背景：ゲーム業界におけるAI活用の潮流")
    pdf.body_text(
        "ゲーム業界においてAI・データ活用は急速に進化しており、競争優位の源泉となっています。"
        "海外大手ゲーム企業はすでにAIを活用したゲームデザイン・マーケティング最適化・"
        "カスタマーサポート自動化を実現しています。EXNOAとして、この変化に対応し"
        "競争力を維持・強化するために、2025年をAI活用元年と位置づけます。"
    )
    pdf.section_title("業界トレンドと当社の現状ギャップ", level=2)
    cols = [("領域", 60), ("業界先進事例", 65), ("当社現状", 45)]
    widths = [60, 65, 45]
    pdf.table_header(cols)
    rows = [
        ("KPI分析", "リアルタイム・自然言語問い合わせ", "バッチ処理・SQL専任"),
        ("マーケティング", "AI自動最適化・予測入札", "人手による調整"),
        ("コンテンツ推薦", "深層学習による個人最適化", "ルールベース推薦"),
        ("離脱予測", "MLによる事前介入自動化", "事後対応中心"),
        ("CS対応", "AIチャットボット60%自動化", "人力対応100%"),
    ]
    for i, row in enumerate(rows):
        pdf.table_row(row, widths, alt=(i % 2 == 1))
    pdf.ln(3)

    pdf.section_title("2. 2025年AI・データ活用ロードマップ")
    pdf.section_title("フェーズ1: データ基盤強化（2025年Q1〜Q2）", level=2)
    pdf.bullet("クラウドデータウェアハウスへの全社データ統合")
    pdf.bullet("リアルタイムストリーミング処理基盤の構築")
    pdf.bullet("ビジネスユーザーがSQLなしでデータ分析できるBIツール整備")
    pdf.bullet("自然言語でのデータ問い合わせ環境（Text-to-SQL AI）の導入")
    pdf.bullet("全タイトル横断のKPIダッシュボード統合")
    pdf.ln(2)
    pdf.section_title("フェーズ2: AI施策の本格実装（2025年Q3〜Q4）", level=2)
    pdf.bullet("ユーザー離脱予測AIの全タイトル展開")
    pdf.bullet("広告クリエイティブ効果予測AIの実運用")
    pdf.bullet("ゲーム内コンテンツ推薦エンジンのパーソナライズ強化")
    pdf.bullet("AI生成コンテンツ（画像・テキスト）のゲーム開発への試験的活用")
    pdf.bullet("カスタマーサポートAIチャットボットの段階的導入")

    pdf.section_title("3. データ活用のユースケース詳細")
    pdf.body_text(
        "以下に、2025年に重点的に取り組むAI・データ活用のユースケースを示します。"
        "各ユースケースは実際のビジネス課題に直結しており、ROIが計測可能なものを優先しています。"
    )
    pdf.section_title("ユースケース1: マーケティングROI最大化", level=2)
    pdf.body_text(
        "現状: 広告効果の測定に時間がかかり、クリエイティブの改善サイクルが遅い。\n"
        "目標: AIによるバナー広告効果予測で制作費用を20%削減、ROAS15%向上。\n"
        "実現手段: 過去の配信実績データをもとに、クリエイティブ要素（デザイン・コピー・"
        "CTA）と効果指標（CTR/CVR）の相関をAIが学習。新規制作前に効果スコアを予測し、"
        "高スコアクリエイティブのみ制作・配信する選択と集中を実現。"
    )
    pdf.section_title("ユースケース2: ゲームKPIの自然言語分析", level=2)
    pdf.body_text(
        "現状: データ分析にはSQL専任エンジニアが必要で、ビジネス側の分析要望に時間がかかる。\n"
        "目標: プロデューサー・マーケターが自然言語で直接データを問い合わせられる環境の実現。\n"
        "実現手段: AI（大規模言語モデル）を活用したText-to-SQL変換により、"
        "「先月ARPPUが最も高いタイトルは？」「夏イベント前後でDAUはどう変化した？」"
        "といった質問を直接データベースに問い合わせ、即座に回答を得られるようにする。"
    )
    pdf.section_title("ユースケース3: 構造化＋非構造化データの統合分析", level=2)
    pdf.body_text(
        "現状: KPIデータ（数値）と定性情報（ユーザーレビュー・社内レポート）は別々に管理。\n"
        "目標: 「なぜDAUが下がったのか」を数値データと定性情報を組み合わせて深掘り分析。\n"
        "実現手段: AIエージェントが構造化データ（SQL分析）と非構造化データ（ドキュメント検索）"
        "を自動で統合し、「数値で見えている問題」の背景にある「定性的な原因」まで"
        "一気通貫で分析・回答できる仕組みを実現。従来のデータサイロを解消し、"
        "データドリブンな意思決定のスピードと質を大幅に向上させる。"
    )

    pdf.section_title("4. 期待効果と投資計画")
    pdf.kpi_row("データ分析工数削減", "エンジニア工数-40%", "（年間試算）")
    pdf.kpi_row("マーケティングROAS向上", "+15〜20%", "（AI最適化による）")
    pdf.kpi_row("ユーザーリテンション向上", "継続率+5〜8pt", "（離脱予測施策）")
    pdf.kpi_row("ARPPU向上", "+8〜12%", "（パーソナライズ施策）")
    pdf.kpi_row("意思決定スピード向上", "分析リードタイム-70%", "（Text-to-SQL AI）")

    pdf.output(f"{OUTPUT_DIR}/exnoa_ai_data_strategy_2025.pdf")
    print(f"✓ exnoa_ai_data_strategy_2025.pdf 生成完了")


# ================================================================
# メイン実行
# ================================================================
if __name__ == "__main__":
    print("=== EXNOA / DMM GAMES デモ用PDF生成開始 ===")

    # フォントをダウンロード
    reg_font, bold_font = download_fonts()

    # 各PDFを生成
    create_annual_report(reg_font, bold_font)
    create_marketing_strategy(reg_font, bold_font)
    create_touken_ranbu_report(reg_font, bold_font)
    create_kancolle_report(reg_font, bold_font)
    create_ai_data_strategy(reg_font, bold_font)

    print(f"\n=== 全PDF生成完了 ===")
    print(f"出力先: {OUTPUT_DIR}/")
    import os
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith(".pdf"):
            size = os.path.getsize(f"{OUTPUT_DIR}/{f}")
            print(f"  {f}: {size:,} bytes")
