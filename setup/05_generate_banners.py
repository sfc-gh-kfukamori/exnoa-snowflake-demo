#!/usr/bin/env python3
"""
DMM GAMES Demo — バナー広告画像生成スクリプト
AD_BANNERSテーブルに対応するダミーバナー画像をPillowで生成
"""

import os
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "banners")
FONT_DIR = os.path.join(os.path.dirname(__file__), "..")

# ゲーム別カラーテーマ
GAME_THEMES = {
    "刀剣乱舞ONLINE": {
        "bg_start": (30, 60, 120), "bg_end": (80, 140, 200),
        "accent": (232, 180, 160), "badge": (200, 80, 60),
    },
    "艦隊これくしょん -艦これ-": {
        "bg_start": (20, 50, 90), "bg_end": (40, 100, 160),
        "accent": (74, 127, 165), "badge": (60, 140, 180),
    },
    "神姫PROJECT": {
        "bg_start": (50, 20, 80), "bg_end": (100, 50, 160),
        "accent": (139, 92, 246), "badge": (160, 80, 200),
    },
    "コードギアス 反逆のルルーシュ ロストストーリーズ": {
        "bg_start": (20, 20, 60), "bg_end": (60, 30, 120),
        "accent": (29, 78, 216), "badge": (180, 40, 40),
    },
    "文豪とアルケミスト": {
        "bg_start": (40, 20, 50), "bg_end": (90, 50, 110),
        "accent": (124, 58, 237), "badge": (140, 60, 180),
    },
}

# バナーデータ (AD_BANNERSテーブルから取得)
BANNERS = [
    (1, "300x250", "刀剣乱舞ONLINE", "【期間限定】夏イベント開催中！新刀剣男士が登場", "今すぐ無料プレイ", "キャラクター訴求", "希少性訴求"),
    (2, "728x90", "刀剣乱舞ONLINE", "夏イベント参加で★5刀剣男士確定GET！", "イベントに参加する", "イベント訴求", "感情訴求"),
    (3, "320x50", "刀剣乱舞ONLINE", "刀剣乱舞ONLINE 夏の陣開幕", "無料プレイ", "キャラクター訴求", "感情訴求"),
    (4, "300x250", "刀剣乱舞ONLINE", "刀剣乱舞ONLINE 9周年ありがとうキャンペーン！", "9周年キャンペーンを確認", "イベント訴求", "感情訴求"),
    (5, "728x90", "刀剣乱舞ONLINE", "久しぶりでも安心！9周年復帰キャンペーン開催中", "復帰する", "イベント訴求", "感情訴求"),
    (6, "300x250", "艦隊これくしょん -艦これ-", "【艦これ】冬イベント2024 甲作戦司令部", "出撃する", "イベント訴求", "希少性訴求"),
    (7, "728x90", "艦隊これくしょん -艦これ-", "艦これ冬イベ2024 E-5新艦娘「矢矧改二」実装", "今すぐ出撃", "キャラクター訴求", "希少性訴求"),
    (8, "300x250", "神姫PROJECT", "【新実装】SSR神姫「ティアマト」降臨！", "神姫を召喚する", "キャラクター訴求", "希少性訴求"),
    (9, "728x90", "神姫PROJECT", "神姫PROJECT 新SSR神姫実装！召喚確率UP中", "ガチャを引く", "キャラクター訴求", "希少性訴求"),
    (10, "300x250", "神姫PROJECT", "DMM GAMESの人気RPG 神姫PROJECT", "無料で始める", "機能訴求", "機能訴求"),
    (11, "300x250", "コードギアス 反逆のルルーシュ ロストストーリーズ", "【コードギアス ロストストーリーズ】2周年記念！", "2周年キャンペーンを確認", "キャラクター訴求", "感情訴求"),
    (12, "728x90", "コードギアス 反逆のルルーシュ ロストストーリーズ", "2周年SSR確定！ルルーシュ・スザクが揃う今がチャンス", "スカウトする", "キャラクター訴求", "希少性訴求"),
    (13, "320x50", "コードギアス 反逆のルルーシュ ロストストーリーズ", "コードギアス ロストストーリーズ 2周年", "参加する", "イベント訴求", "感情訴求"),
    (14, "300x250", "コードギアス 反逆のルルーシュ ロストストーリーズ", "新章開幕！オリジナルキャラクター登場", "新章を体験する", "キャラクター訴求", "感情訴求"),
    (15, "728x90", "コードギアス 反逆のルルーシュ ロストストーリーズ", "新章開幕 新規SSRキャラ実装！ピックアップガチャ開催", "ガチャを引く", "キャラクター訴求", "希少性訴求"),
    (16, "300x250", "文豪とアルケミスト", "【文豪とアルケミスト】新文豪「北原白秋」実装！", "白秋を迎える", "キャラクター訴求", "感情訴求"),
    (17, "728x90", "文豪とアルケミスト", "文アル 新文豪「北原白秋」ピックアップガチャ開催", "ガチャを確認", "キャラクター訴求", "希少性訴求"),
]


def load_fonts():
    """Noto Sans JPフォントをロード"""
    bold_path = os.path.join(FONT_DIR, "NotoSansJP-Bold.otf")
    regular_path = os.path.join(FONT_DIR, "NotoSansJP-Regular.otf")
    fonts = {}
    for size in [10, 12, 14, 16, 18, 20, 24, 28]:
        try:
            fonts[f"bold_{size}"] = ImageFont.truetype(bold_path, size)
            fonts[f"regular_{size}"] = ImageFont.truetype(regular_path, size)
        except Exception:
            fonts[f"bold_{size}"] = ImageFont.load_default()
            fonts[f"regular_{size}"] = ImageFont.load_default()
    return fonts


def draw_gradient(draw, width, height, color_start, color_end):
    """グラデーション背景を描画"""
    for y in range(height):
        ratio = y / height
        r = int(color_start[0] + (color_end[0] - color_start[0]) * ratio)
        g = int(color_start[1] + (color_end[1] - color_start[1]) * ratio)
        b = int(color_start[2] + (color_end[2] - color_start[2]) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))


def draw_decorative_elements(draw, width, height, accent):
    """装飾要素を描画"""
    # 斜めストライプ
    for i in range(-height, width + height, 40):
        draw.line([(i, 0), (i + height, height)],
                  fill=(*accent, 20), width=1)
    # 上部アクセントライン
    draw.rectangle([(0, 0), (width, 3)], fill=accent)


def wrap_text(text, font, max_width, draw):
    """テキストを指定幅で折り返す"""
    lines = []
    current_line = ""
    for char in text:
        test_line = current_line + char
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] > max_width:
            if current_line:
                lines.append(current_line)
            current_line = char
        else:
            current_line = test_line
    if current_line:
        lines.append(current_line)
    return lines


def generate_banner_300x250(banner_id, game, headline, cta, design, appeal, theme, fonts):
    """300x250 バナー生成"""
    w, h = 300, 250
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img, "RGBA")

    draw_gradient(draw, w, h, theme["bg_start"], theme["bg_end"])
    draw_decorative_elements(draw, w, h, theme["accent"])

    # ゲーム名ラベル
    draw.rounded_rectangle([(10, 12), (w - 10, 38)], radius=4,
                           fill=(*theme["accent"], 180))
    # ゲーム名を短縮
    short_name = game if len(game) <= 16 else game[:15] + "…"
    draw.text((w // 2, 25), short_name, fill=(255, 255, 255),
              font=fonts["bold_12"], anchor="mm")

    # デザイン/訴求バッジ
    draw.rounded_rectangle([(10, 44), (90, 60)], radius=3,
                           fill=theme["badge"])
    draw.text((50, 52), design[:6], fill=(255, 255, 255),
              font=fonts["regular_10"], anchor="mm")
    draw.rounded_rectangle([(95, 44), (175, 60)], radius=3,
                           fill=(*theme["badge"], 180))
    draw.text((135, 52), appeal[:6], fill=(255, 255, 255),
              font=fonts["regular_10"], anchor="mm")

    # 見出しコピー
    lines = wrap_text(headline, fonts["bold_16"], w - 30, draw)
    y_pos = 75
    for line in lines[:3]:
        draw.text((15, y_pos), line, fill=(255, 255, 255),
                  font=fonts["bold_16"])
        y_pos += 24

    # DMM GAMESロゴ風
    draw.text((15, h - 70), "DMM GAMES", fill=(*theme["accent"], 200),
              font=fonts["regular_12"])

    # CTAボタン
    btn_y = h - 50
    draw.rounded_rectangle([(30, btn_y), (w - 30, btn_y + 36)],
                           radius=18, fill=theme["badge"])
    draw.text((w // 2, btn_y + 18), cta, fill=(255, 255, 255),
              font=fonts["bold_14"], anchor="mm")

    # 枠線
    draw.rectangle([(0, 0), (w - 1, h - 1)], outline=(*theme["accent"], 100), width=1)
    return img


def generate_banner_728x90(banner_id, game, headline, cta, design, appeal, theme, fonts):
    """728x90 バナー生成"""
    w, h = 728, 90
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img, "RGBA")

    draw_gradient(draw, w, h, theme["bg_start"], theme["bg_end"])

    # 上部アクセント
    draw.rectangle([(0, 0), (w, 2)], fill=theme["accent"])

    # 左: ゲーム名
    draw.rounded_rectangle([(10, 8), (160, 32)], radius=4,
                           fill=(*theme["accent"], 180))
    short_name = game if len(game) <= 12 else game[:11] + "…"
    draw.text((85, 20), short_name, fill=(255, 255, 255),
              font=fonts["bold_12"], anchor="mm")

    # バッジ
    draw.rounded_rectangle([(10, 38), (80, 52)], radius=3,
                           fill=theme["badge"])
    draw.text((45, 45), design[:6], fill=(255, 255, 255),
              font=fonts["regular_10"], anchor="mm")

    # 中央: 見出し
    headline_short = headline if len(headline) <= 28 else headline[:27] + "…"
    draw.text((175, 30), headline_short, fill=(255, 255, 255),
              font=fonts["bold_18"])

    # DMM GAMES
    draw.text((175, 58), "DMM GAMES", fill=(*theme["accent"], 200),
              font=fonts["regular_10"])

    # 右: CTAボタン
    btn_x = w - 170
    draw.rounded_rectangle([(btn_x, 22), (w - 15, 68)],
                           radius=23, fill=theme["badge"])
    cta_short = cta if len(cta) <= 10 else cta[:9] + "…"
    draw.text(((btn_x + w - 15) // 2, 45), cta_short,
              fill=(255, 255, 255), font=fonts["bold_14"], anchor="mm")

    draw.rectangle([(0, 0), (w - 1, h - 1)], outline=(*theme["accent"], 100), width=1)
    return img


def generate_banner_320x50(banner_id, game, headline, cta, design, appeal, theme, fonts):
    """320x50 バナー生成"""
    w, h = 320, 50
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img, "RGBA")

    draw_gradient(draw, w, h, theme["bg_start"], theme["bg_end"])
    draw.rectangle([(0, 0), (w, 2)], fill=theme["accent"])

    # 見出し（1行）
    headline_short = headline if len(headline) <= 18 else headline[:17] + "…"
    draw.text((8, 12), headline_short, fill=(255, 255, 255),
              font=fonts["bold_12"])

    # DMM GAMES
    draw.text((8, 32), "DMM GAMES", fill=(*theme["accent"], 180),
              font=fonts["regular_10"])

    # CTAボタン
    btn_x = w - 100
    draw.rounded_rectangle([(btn_x, 10), (w - 8, 40)],
                           radius=15, fill=theme["badge"])
    cta_short = cta if len(cta) <= 6 else cta[:5] + "…"
    draw.text(((btn_x + w - 8) // 2, 25), cta_short,
              fill=(255, 255, 255), font=fonts["bold_12"], anchor="mm")

    draw.rectangle([(0, 0), (w - 1, h - 1)], outline=(*theme["accent"], 100), width=1)
    return img


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fonts = load_fonts()

    for banner_id, size, game, headline, cta, design, appeal in BANNERS:
        theme = GAME_THEMES.get(game, GAME_THEMES["刀剣乱舞ONLINE"])

        if size == "300x250":
            img = generate_banner_300x250(banner_id, game, headline, cta, design, appeal, theme, fonts)
        elif size == "728x90":
            img = generate_banner_728x90(banner_id, game, headline, cta, design, appeal, theme, fonts)
        elif size == "320x50":
            img = generate_banner_320x50(banner_id, game, headline, cta, design, appeal, theme, fonts)
        else:
            continue

        path = os.path.join(OUTPUT_DIR, f"banner_{banner_id}.png")
        img.save(path)
        print(f"  Generated: banner_{banner_id}.png ({size}) — {game}")

    print(f"\nDone! {len(BANNERS)} banners saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
