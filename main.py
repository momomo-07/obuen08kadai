from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime

app = Flask(__name__)

# 接待モード時にプレイヤーの手に対してCPUが出す「負ける手」
SETTAI_CPU_HAND = {
    "rock": "scissor",
    "scissor": "paper",
    "paper": "rock",
}

URANAI_RESULTS = [5, 1, 3, 2, 4]
URANAI_MESSAGES = {
    5: "最高の一日になります！何事もうまくいくでしょう。",
    4: "良いことがありそうです。積極的に行動しましょう。",
    3: "平穏な一日です。いつも通りのペースを大切に。",
    2: "少し注意が必要な日です。忘れ物に気をつけましょう。",
    1: "今日は無理をせず、ゆっくり休むのが吉です。",
}
INVALID_INPUT_MESSAGE = "入力不備で占えませんでした"

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # URLのクエリ ?is_settai=1 を見て初期チェック状態を決める
    is_settai = request.args.get("is_settai") == "1"
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html', is_settai=is_settai)


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # 接待モードのチェック状態を取得（チェック時のみ値が入る）
    is_settai = bool(request.form.get("is_settai"))

    # 接待モードONのときの処理
    if is_settai:
        if not hand:  # 手が未選択（None）の場合はグーにする
            hand = "rock"
        cpu = SETTAI_CPU_HAND[hand]
    else:
        cpu = random.choice(["rock", "scissor", "paper"])

        URANAI_RESULTS = [5, 1, 3, 2, 4]
        URANAI_MESSAGES = {
            5: "最高の一日になります！何事もうまくいくでしょう。",
            4: "良いことがありそうです。積極的に行動しましょう。",
            3: "平穏な一日です。いつも通りのペースを大切に。",
            2: "少し注意が必要な日です。忘れ物に気をつけましょう。",
            1: "今日は無理をせず、ゆっくり休むのが吉です。",
        }
        INVALID_INPUT_MESSAGE = "入力不備で占えませんでした"

    # じゃんけん処理
    is_win = False
    if hand and SETTAI_CPU_HAND.get(hand) == cpu:
        result_message = "あなたの勝ちです！"
        is_win = True
    elif hand and hand == cpu:
        result_message = "あいこです"
    else:
        result_message = "あなたの負けです..."

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win,
                           is_settai=is_settai)
    # pass # 関数の中身を空にできないので、pass構文を使って埋めてます

#占い
def calculate_uranai(birthday_str, name_str):
    name = (name_str or "").strip()
    if not name or not birthday_str:
        return 1, INVALID_INPUT_MESSAGE, name

    try:
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        return 1, INVALID_INPUT_MESSAGE, name

    today_int = int(datetime.now().strftime("%Y%m%d"))
    birth_int = int(birth_date.strftime("%Y%m%d"))

    diff = abs(today_int - birth_int)
    index = (diff * len(name)) % 5
    rank = URANAI_RESULTS[index]
    message = URANAI_MESSAGES[rank]
    return rank, message, name

@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    birthday_str = request.form.get("birthday", "")
    name_str = request.form.get("name", "")

    rank, message, name = calculate_uranai(birthday_str, name_str)

    return render_template(
        'uranai_play.html',
        name=name,
        birthday=birthday_str,
        rank=rank,
        message=message,
    )


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=1190, debug=True)