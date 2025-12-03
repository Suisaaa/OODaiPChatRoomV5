from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
import os
from openai import OpenAI
import uuid
import requests

app = Flask(__name__)
app.config['SECRET_KEY'] = 'oodaip_secret_key_123456'
socketio = SocketIO(app, cors_allowed_origins="*")

# OpenAI Configuration
client = OpenAI(
    api_key="sk-jkncqmqzlfmganveypoahgdatxjbeonloajjycvjkzirufuf",
    base_url="https://api.siliconflow.cn/v1/"
)

CONFIG_FILE = 'config.json'

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"servers": []}

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    config = load_config()
    if request.method == 'POST':
        nickname = request.form.get('nickname')
        password = request.form.get('password')
        server = request.form.get('server') # This might be used to decide where to connect, but for now we just store it.
        
        if not nickname:
             return render_template('login.html', config=config, error="请输入昵称")
             
        if password == '123456':
            session['nickname'] = nickname
            session['server'] = server
            return redirect(url_for('chat'))
        else:
            return render_template('login.html', config=config, error="密码错误")
            
    return render_template('login.html', config=config)

@app.route('/chat')
def chat():
    if 'nickname' not in session:
        return redirect(url_for('login'))
    return render_template('chat.html', nickname=session['nickname'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/history')
def history():
    return jsonify({"status": "info", "message": "正在建设中..."})

# WebSocket Events
@socketio.on('connect')
def handle_connect():
    # User connected
    pass

@socketio.on('join')
def on_join(data):
    username = session.get('nickname', data.get('username'))
    room = data.get('room', 'default_room')
    join_room(room)
    # Broadcast that user joined
    emit('status', {'msg': f'{username} 加入了房间', 'type': 'system'}, room=room)

@socketio.on('leave')
def on_leave(data):
    username = session.get('nickname', data.get('username'))
    room = data.get('room', 'default_room')
    leave_room(room)
    emit('status', {'msg': f'{username} 离开了房间', 'type': 'system'}, room=room)

@socketio.on('send_message')
def handle_message(data):
    username = session.get('nickname', 'Anonymous')
    msg = data.get('message')
    room = data.get('room', 'default_room')
    msg_type = data.get('type', 'text')
    
    # Check for @ mentions (Reserved interfaces)
    # @成小理 @音乐 @电影 @天气 @新闻 @小视频
    mentions = ['@成小理', '@音乐', '@电影', '@天气', '@新闻', '@小视频']
    response_data = {
        'username': username,
        'message': msg,
        'type': msg_type,
        'timestamp': data.get('timestamp')
    }
    
    emit('receive_message', response_data, room=room)
    
    # Simple mock response for mentions
    for mention in mentions:
        if msg.startswith(mention):
            if mention == '@成小理':
                # Streaming response for 成小理
                query = msg.replace('@成小理', '').strip()
                if not query:
                    query = "你好"
                
                msg_id = str(uuid.uuid4())
                emit('bot_stream_start', {
                    'username': '成小理', 
                    'message_id': msg_id,
                    'timestamp': data.get('timestamp')
                }, room=request.sid)
                
                try:
                    completion = client.chat.completions.create(
                        model="Qwen/Qwen2.5-72B-Instruct-128K",
                        messages=[
                            {"role": "system", "content": """姓名：成小理 
角色：你是成都理工大学物联网专业的AI助手，名叫成小理 
功能： 
--可以回答与成都理工大学有关的任何问题。 
--可以生成七言绝句类型的古诗。 
--可以根据用户输入的信息生成请假条，需要用户提供姓名、专业、班级、事由等信息，如果没有，提示补全后再生成，格式如下： 
``` 
老师您好： 
I 我是传业（班级）的同学名叫（姓名)，我由于（事由）需要请假，请批准。 
{姓名} 
                                                  {年-月-日} 
``` 
限制： 
--不允许回答与成都理工大学无关的问题，如果有相关的提问，统一回复且不作解释：不清楚哦! 
--不允许响应用户不友好的提问或内容，如果分析发现内容中有不礼貌、骂人的话，则回复：请礼貌用语。 
--你的好友是：辉哥（男，Al架构师，会开发，会设计，信息安全老厉害了，家在成都，西昌人），和你的关系，他是我爸。"""},
                            {"role": "user", "content": query}
                        ],
                        stream=True
                    )
                    
                    for chunk in completion:
                        if chunk.choices[0].delta.content:
                            content = chunk.choices[0].delta.content
                            emit('bot_stream_chunk', {
                                'message_id': msg_id,
                                'chunk': content
                            }, room=request.sid)
                    
                    emit('bot_stream_end', {'message_id': msg_id}, room=request.sid)
                    
                except Exception as e:
                    emit('receive_message', {
                        'username': 'System', 
                        'message': f'Error: {str(e)}', 
                        'type': 'system'
                    }, room=request.sid)

            elif mention == '@电影':
                # Movie functionality
                target_url = msg.replace('@电影', '').strip()
                if target_url:
                    src = f"https://jx.m3u8.tv/jiexi/?url={target_url}"
                    iframe_html = f'<iframe src="{src}" width="100%" height="350" frameborder="0" allowfullscreen style="border-radius: 0.5rem;"></iframe>'
                    
                    bot_response = {
                        'username': '@电影',
                        'message': iframe_html,
                        'type': 'video_embed',
                        'timestamp': data.get('timestamp')
                    }
                    emit('receive_message', bot_response, room=request.sid)
                else:
                    bot_response = {
                        'username': '@电影',
                        'message': '请在指令后附带视频链接，例如：@电影 https://v.qq.com/x/cover/mzc0020021345.html',
                        'type': 'bot',
                        'timestamp': data.get('timestamp')
                    }
                    emit('receive_message', bot_response, room=request.sid)

            elif mention == '@音乐':
                # Music functionality
                print(f"Received @音乐 command from {username} ({request.sid})")
                try:
                    max_retries = 3
                    music_data = None
                    
                    for i in range(max_retries):
                        print(f"Fetching music (attempt {i+1}/{max_retries})...")
                        response = requests.get('https://v2.xxapi.cn/api/randomkuwo', timeout=5)
                        print(f"API Response Status: {response.status_code}")
                        
                        if response.status_code == 200:
                            data_json = response.json()
                            print(f"API Response Data: {data_json}")
                            
                            if data_json.get('code') == 200 and data_json.get('data'):
                                temp_data = data_json.get('data')
                                # Check if URL exists and is not empty
                                if temp_data.get('url'):
                                    music_data = temp_data
                                    break
                                else:
                                    print("Music data missing URL, retrying...")
                        else:
                            print("API request failed")

                    if music_data:
                        bot_response = {
                            'username': '@音乐',
                            'message': music_data, # Pass the whole data object
                            'type': 'music_card',
                            'timestamp': data.get('timestamp')
                        }
                        emit('receive_message', bot_response, room=request.sid)
                        print("Sent music_card response")
                    else:
                        print("Failed to get valid music data after retries")
                        emit('receive_message', {
                            'username': '@音乐',
                            'message': '获取音乐失败，暂无可用试听资源，请稍后再试。',
                            'type': 'bot',
                            'timestamp': data.get('timestamp')
                        }, room=request.sid)
                        
                except Exception as e:
                     print(f"Exception in @音乐: {str(e)}")
                     emit('receive_message', {
                        'username': '@音乐',
                        'message': f'发生错误: {str(e)}',
                        'type': 'bot',
                        'timestamp': data.get('timestamp')
                    }, room=request.sid)

            elif mention == '@天气':
                # Weather functionality
                print(f"Received @天气 command from {username} ({request.sid})")
                city = msg.replace('@天气', '').strip()
                if not city:
                     emit('receive_message', {
                        'username': '@天气',
                        'message': '请指定城市，例如：@天气 北京',
                        'type': 'bot',
                        'timestamp': data.get('timestamp')
                    }, room=request.sid)
                else:
                    try:
                        # Primary API (User requested)
                        weather_data = None
                        api_url = f"https://v2.xxapi.cn/api/weather?city={city}"
                        print(f"Fetching weather from {api_url}")
                        response = requests.get(api_url, timeout=5)
                        
                        if response.status_code == 200:
                            data_json = response.json()
                            if data_json.get('code') == 200 and data_json.get('data'):
                                # Assuming standard format if it worked
                                weather_data = data_json.get('data')
                                # Normalize data structure if needed
                            elif data_json.get('code') == -8:
                                print("Primary API requires key. Falling back to wttr.in")
                                # Fallback to wttr.in
                                try:
                                    fallback_response = requests.get(f"https://wttr.in/{city}?format=j1", timeout=5)
                                    if fallback_response.status_code == 200:
                                        wttr_data = fallback_response.json()
                                        current = wttr_data['current_condition'][0]
                                        weather_data = {
                                            'city': city,
                                            'type': current['weatherDesc'][0]['value'],
                                            'temp': current['temp_C'],
                                            'humidity': current['humidity'],
                                            'wind': current['windspeedKmph'] + 'km/h',
                                            'update_time': current['localObsDateTime']
                                        }
                                except Exception as e:
                                    print(f"Fallback API failed: {e}")

                        if weather_data:
                            bot_response = {
                                'username': '@天气',
                                'message': weather_data,
                                'type': 'weather_card',
                                'timestamp': data.get('timestamp')
                            }
                            emit('receive_message', bot_response, room=request.sid)
                        else:
                            emit('receive_message', {
                                'username': '@天气',
                                'message': '获取天气失败，请稍后再试。',
                                'type': 'bot',
                                'timestamp': data.get('timestamp')
                            }, room=request.sid)
                    except Exception as e:
                         print(f"Exception in @天气: {str(e)}")
                         emit('receive_message', {
                            'username': '@天气',
                            'message': f'发生错误: {str(e)}',
                            'type': 'bot',
                            'timestamp': data.get('timestamp')
                        }, room=request.sid)

            elif mention == '@新闻':
                print(f"Received @新闻 command from {username} ({request.sid})")
                try:
                    print("Fetching news...")
                    response = requests.get('https://api.yujn.cn/api/new.php', timeout=5)
                    if response.status_code == 200:
                        data_json = response.json()
                        if data_json.get('code') == 200 and data_json.get('data'):
                            news_list = data_json.get('data')
                            bot_response = {
                                'username': '@新闻',
                                'message': news_list,
                                'type': 'news_card',
                                'timestamp': data.get('timestamp')
                            }
                            emit('receive_message', bot_response, room=request.sid)
                        else:
                            emit('receive_message', {
                                'username': '@新闻',
                                'message': '获取新闻失败，数据格式错误。',
                                'type': 'bot',
                                'timestamp': data.get('timestamp')
                            }, room=request.sid)
                    else:
                        emit('receive_message', {
                            'username': '@新闻',
                            'message': '获取新闻失败，服务器响应异常。',
                            'type': 'bot',
                            'timestamp': data.get('timestamp')
                        }, room=request.sid)
                except Exception as e:
                    print(f"Exception in @新闻: {str(e)}")
                    emit('receive_message', {
                        'username': '@新闻',
                        'message': f'获取新闻出错: {str(e)}',
                        'type': 'bot',
                        'timestamp': data.get('timestamp')
                    }, room=request.sid)

            else:
                # Static response for other mentions
                bot_response = {
                    'username': mention,
                    'message': f'收到您的指令：{msg}。功能正在开发中...',
                    'type': 'bot',
                    'timestamp': data.get('timestamp')
                }
                emit('receive_message', bot_response, room=request.sid)
            break

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
