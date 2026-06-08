from flask import Flask, request, jsonify, abort
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import gpt_query
import db_query

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["3 per day", "2 per minute"]
)

@app.route('/validate', methods=['POST'])
@limiter.limit("5 per minute", override_defaults=True)
def get_key_validation():
    try:
        if gpt_query.is_valid(request.get_json()["key"]):
            return "", 204
        else:
            return 
    except:
        abort(503)

@app.route('/keyword/nokey', methods=['POST'])
def get_keyword_without_key():
    try:
        user_text = request.get_json()["user_text"]
        if len(user_text) > 1600:
            abort(413)
        
        summary = gpt_query.summary(user_text)

        print(summary)
        keywords = gpt_query.extract_keyword(summary)

        print(keywords)
        if keywords:
            return jsonify({'keywords':keywords})
        else:
            abort(503)
    except:
        abort(503)

@app.route('/keyword/key', methods=['POST'])
@limiter.limit("2 per minute", override_defaults=True)
def get_keyword_with_key():
    # requset must be like: {'user_text': str}
    try:
        user_text = request.get_json()["user_text"]
        user_key = request.get_json()["key"]
        if not user_key:
            abort(403)
        
        summary = gpt_query.summary(user_text, user_key)

        print(summary)
        keywords = gpt_query.extract_keyword(summary, user_key)

        print(keywords)

        if keywords:
            return jsonify({'keywords':keywords})
        else:
            abort(503)
    except:
        abort(503)

@app.route('/db/list', methods=['POST'])
@limiter.limit("30 per minute", override_defaults=True)
def get_music_list():
    keywords = request.get_json()["keywords"]
    if not keywords:
        abort(403)
    keywords = [int(i) for i in keywords]

    return db_query.keyword_find(keywords)

@app.route('/db/musicinfo', methods=['POST'])
@limiter.limit("30 per minute", override_defaults=True)
def get_music_info():
    # requset must be like: {'user_text': str}
    try:
        music_id = request.get_json()["music_id"]
        music_id = int(music_id)

        result = db_query.music_find(music_id)
        if not result:
            abort(403)
        else:
            return result
    except:
        abort(403)

@app.route('/test', methods=['POST'])
@limiter.limit("5 per minute", override_defaults=True)
def test():
    if request.form.get('text')=="hello":
        abort(418)
    return jsonify({'message':"I'm alive", 'keyword':[1,2,3]})

if __name__ == '__main__':
    app.run(debug=True, threaded=True)