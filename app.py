from flask import Flask, render_template, request, jsonify
import pandas as pd
import random
import os
from pathlib import Path 

app = Flask(__name__)

# --- データの読み込みと準備 ---
# 1. app.pyが置かれているディレクトリ（フォルダ）を取得
BASE_DIR = Path(__file__).resolve().parent

file_names = [f'area{i}.csv' for i in range(1, 17)] 
data_frames = []
df = pd.DataFrame() 

for file_name in file_names:
    # 2. 読み込みたいファイルの正確なパスを作成
    file_path = BASE_DIR / file_name

    try:
        # 3. 作成したフルパスを使ってファイルを読み込む
        temp_df = pd.read_csv(file_path, encoding='shift_jis') 
        data_frames.append(temp_df)
    except FileNotFoundError:
        print(f"エラー: ファイルが見つかりません: {file_path}")
    except Exception as e:
        print(f"データの読み込みエラー: {file_name} - {e}")


# 読み込んだすべてのデータフレームを一つのdfに結合
if data_frames:
    df = pd.concat(data_frames, ignore_index=True) 
    df['市外局番'] = df['市外局番'].astype(str)
else:
    print("致命的なエラー: データを読み込めるファイルがありません。プログラムを終了します。")
    exit() 

unique_codes = df['市外局番'].dropna().unique().tolist()
# ------------------------------------------------------------------


# --- ゲームロジック関数（app.pyに追加） ---
def find_area_by_code(input_code):
    # 1. 完全一致で検索する
    result = df[df['市外局番'] == input_code]

    if not result.empty:
        return result['番号区画'].tolist()
    
    # 2. 3桁以下の市外局番（大都市圏など）の検索を試みる
    partial_result = df[df['市外局番'].str.startswith(input_code)]

    if not partial_result.empty:
        return partial_result['番号区画'].tolist()
        
    return ["該当する地域情報が見つかりませんでした。"]


# --- Webページ（Flaskルート）の設定 ---

@app.route('/')
def index():
    # ゲームの初期画面を表示する
    question_code = random.choice(unique_codes)
    return render_template('game.html', question_code=question_code)

@app.route('/check_answer', methods=['POST'])
def check_answer():
    # 回答の判定を行い、結果と次の問題を返す
    question_code = request.form.get('question_code')
    user_answer = request.form.get('user_answer')

    stripped_answer = user_answer.strip() 
    correct_areas = find_area_by_code(question_code)
    
    is_correct = False
    
    # 判定ロジック
    if stripped_answer:
        for area in correct_areas:
            if stripped_answer.lower() in area.lower():
                is_correct = True
                break
    
    # 次の問題の準備
    next_question_code = random.choice(unique_codes)
    
    # 結果をJSON形式でフロントエンドに返す
    return jsonify({
        'is_correct': is_correct,
        'correct_areas': correct_areas,
        'next_question': next_question_code
    })

# --- サーバー起動 ---
if __name__ == '__main__':
    # デバッグモードでサーバーを起動
    app.run(debug=True)