# app.py (Tek dosya - HTML içinde, templates klasörü olmadan)
import os
import json
import asyncio
import random
import threading
import time
import requests
import socket
import urllib.request
from datetime import datetime
from typing import List, Dict, Optional
from pyrogram import Client
from flask import Flask, request, jsonify, render_template_string
import logging

# Flask uygulaması
app = Flask(__name__)
app.secret_key = 'spammer_system_secret_key_2026'

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============== HTML KODU (direkt içinde) ==============
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Telegram Spammer Sistemi</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 { color: #fff; text-align: center; margin-bottom: 30px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: rgba(255,255,255,0.95);
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            text-align: center;
        }
        .stat-number { font-size: 2.5em; font-weight: bold; color: #667eea; }
        .stat-label { color: #666; font-size: 0.9em; margin-top: 5px; }
        .panel {
            background: rgba(255,255,255,0.95);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        .panel h2 { color: #667eea; margin-bottom: 15px; border-bottom: 2px solid #eee; padding-bottom: 10px; }
        .input-group {
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
            flex-wrap: wrap;
        }
        .input-group input, .input-group select {
            flex: 1;
            min-width: 150px;
            padding: 12px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
            transition: border-color 0.3s;
        }
        .input-group input:focus, .input-group select:focus {
            outline: none;
            border-color: #667eea;
        }
        .btn {
            padding: 12px 25px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            color: #fff;
        }
        .btn-primary { background: #667eea; }
        .btn-primary:hover { background: #5a67d8; transform: translateY(-2px); }
        .btn-success { background: #48bb78; }
        .btn-success:hover { background: #38a169; transform: translateY(-2px); }
        .btn-danger { background: #fc8181; }
        .btn-danger:hover { background: #f56565; transform: translateY(-2px); }
        .btn-warning { background: #ed8936; }
        .btn-warning:hover { background: #dd6b20; transform: translateY(-2px); }
        .btn-secondary { background: #a0aec0; }
        .btn-secondary:hover { background: #718096; transform: translateY(-2px); }
        .btn-sm { padding: 8px 15px; font-size: 12px; }
        .list-container {
            max-height: 250px;
            overflow-y: auto;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 10px;
        }
        .list-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 12px;
            border-bottom: 1px solid #f0f0f0;
            font-size: 13px;
        }
        .list-item:last-child { border-bottom: none; }
        .list-item .text { flex: 1; margin-right: 10px; word-break: break-all; }
        .list-item .actions { display: flex; gap: 5px; flex-shrink: 0; }
        .spammer-item {
            background: #f7fafc;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
            border-left: 4px solid #667eea;
        }
        .spammer-item .info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
            gap: 8px;
            margin-bottom: 10px;
        }
        .spammer-item .info span { font-size: 13px; color: #555; }
        .spammer-item .info strong { color: #2d3748; }
        .status-active { color: #48bb78; font-weight: bold; }
        .status-stopped { color: #fc8181; font-weight: bold; }
        .keep-alive-status {
            background: #48bb78;
            color: #fff;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 12px;
            display: inline-block;
        }
        @media (max-width: 768px) {
            .input-group { flex-direction: column; }
            .input-group input, .input-group select { min-width: 100%; }
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Telegram Spammer Sistemi 
            <span class="keep-alive-status">🔋 6x Keep-Alive Aktif</span>
        </h1>
        
        <div class="stats-grid" id="stats">
            <div class="stat-card">
                <div class="stat-number" id="totalSpammers">0</div>
                <div class="stat-label">Toplam Spammer</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="activeSpammers">0</div>
                <div class="stat-label">Aktif Spammer</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="totalTokens">0</div>
                <div class="stat-label">Token Havuzu</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="totalMessages">0</div>
                <div class="stat-label">Mesaj Havuzu</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="totalSent">0</div>
                <div class="stat-label">Toplam Gönderilen</div>
            </div>
        </div>
        
        <div class="panel">
            <h2>🔑 Token Havuzu</h2>
            <div class="input-group">
                <input type="text" id="tokenInput" placeholder="Bot token girin">
                <button class="btn btn-primary" onclick="addToken()">Ekle</button>
            </div>
            <div class="list-container" id="tokenList"></div>
        </div>
        
        <div class="panel">
            <h2>📝 Mesaj Havuzu</h2>
            <div class="input-group">
                <input type="text" id="messageInput" placeholder="Mesaj girin">
                <button class="btn btn-primary" onclick="addMessage()">Ekle</button>
            </div>
            <div class="list-container" id="messageList"></div>
        </div>
        
        <div class="panel">
            <h2>🚀 Yeni Spammer</h2>
            <div class="input-group">
                <select id="spammerToken" style="flex:1;">
                    <option value="">Token seçin</option>
                </select>
                <input type="text" id="spammerChatId" placeholder="Chat ID" style="flex:1;">
                <select id="spammerMessage" style="flex:1;">
                    <option value="">Mesaj seçin</option>
                </select>
                <input type="number" id="spammerDelay" value="5000" min="1000" max="30000" style="flex:0.5; min-width:100px;">
                <button class="btn btn-success" onclick="createSpammer()">Oluştur</button>
            </div>
            <small>Delay: 1000-30000 ms | Typing efekti otomatik</small>
        </div>
        
        <div class="panel">
            <h2>📊 Spammer'lar 
                <button class="btn btn-danger btn-sm" onclick="stopAll()">Tümünü Durdur</button>
            </h2>
            <div id="spammerList"></div>
        </div>
    </div>
    
    <script>
        function refreshAll() {
            fetch('/api/stats').then(r=>r.json()).then(d=>{
                document.getElementById('totalSpammers').textContent=d.total_spammers;
                document.getElementById('activeSpammers').textContent=d.active_spammers;
                document.getElementById('totalTokens').textContent=d.total_tokens;
                document.getElementById('totalMessages').textContent=d.total_messages;
                document.getElementById('totalSent').textContent=d.total_sent;
            });
            
            fetch('/api/tokens').then(r=>r.json()).then(d=>{
                document.getElementById('tokenList').innerHTML = d.tokens.map(t=>`
                    <div class="list-item">
                        <span class="text">${t}</span>
                        <div class="actions">
                            <button class="btn btn-danger btn-sm" onclick="removeToken('${t}')">Sil</button>
                        </div>
                    </div>
                `).join('');
                document.getElementById('spammerToken').innerHTML = '<option value="">Token seçin</option>' + 
                    d.tokens.map(t=>`<option value="${t}">${t.substring(0,20)}...</option>`).join('');
            });
            
            fetch('/api/messages').then(r=>r.json()).then(d=>{
                document.getElementById('messageList').innerHTML = d.messages.map((m,i)=>`
                    <div class="list-item">
                        <span class="text">${i+1}. ${m}</span>
                        <div class="actions">
                            <button class="btn btn-danger btn-sm" onclick="removeMessage('${m.replace(/'/g,"\\'")}')">Sil</button>
                        </div>
                    </div>
                `).join('');
                document.getElementById('spammerMessage').innerHTML = '<option value="">Otomatik</option>' + 
                    d.messages.map((m,i)=>`<option value="${i}">${i+1}. ${m.substring(0,40)}...</option>`).join('');
            });
            
            fetch('/api/spammers').then(r=>r.json()).then(d=>{
                const spammers = d.spammers;
                document.getElementById('spammerList').innerHTML = Object.keys(spammers).length === 0 ? 
                    '<p style="color:#999;text-align:center;">Spammer yok</p>' :
                    Object.entries(spammers).map(([id, c])=>`
                        <div class="spammer-item">
                            <div class="info">
                                <span><strong>ID:</strong> ${id}</span>
                                <span><strong>Token:</strong> ${c.bot_token.substring(0,20)}...</span>
                                <span><strong>Chat:</strong> ${c.chat_id}</span>
                                <span><strong>Durum:</strong> <span class="${c.status==='running'?'status-active':'status-stopped'}">${c.status==='running'?'✅ Aktif':'⏸️ Durduruldu'}</span></span>
                                <span><strong>Gönderilen:</strong> ${c.sent_count||0}</span>
                                <span><strong>Delay:</strong> ${c.delay_ms}ms</span>
                            </div>
                            <div style="display:flex;gap:10px;flex-wrap:wrap;">
                                ${c.status==='running' ? 
                                    `<button class="btn btn-warning btn-sm" onclick="stopSpam('${id}')">Durdur</button>` :
                                    `<button class="btn btn-success btn-sm" onclick="startSpam('${id}')">Başlat</button>`
                                }
                                <button class="btn btn-danger btn-sm" onclick="removeSpammer('${id}')">Sil</button>
                            </div>
                        </div>
                    `).join('');
            });
        }
        
        function addToken() {
            const t = document.getElementById('tokenInput').value.trim();
            if(!t) return alert('Token girin!');
            fetch('/api/add-token',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token:t})})
            .then(r=>r.json()).then(d=>{if(d.success){document.getElementById('tokenInput').value='';refreshAll();}else alert(d.message);});
        }
        
        function removeToken(t) {
            if(!confirm('Silinsin mi?')) return;
            fetch('/api/remove-token',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token:t})})
            .then(()=>refreshAll());
        }
        
        function addMessage() {
            const m = document.getElementById('messageInput').value.trim();
            if(!m) return alert('Mesaj girin!');
            fetch('/api/add-message',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})})
            .then(r=>r.json()).then(d=>{if(d.success){document.getElementById('messageInput').value='';refreshAll();}else alert(d.message);});
        }
        
        function removeMessage(m) {
            if(!confirm('Silinsin mi?')) return;
            fetch('/api/remove-message',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})})
            .then(()=>refreshAll());
        }
        
        function createSpammer() {
            const token = document.getElementById('spammerToken').value;
            const chat = document.getElementById('spammerChatId').value.trim();
            const msg = document.getElementById('spammerMessage').value;
            const delay = parseInt(document.getElementById('spammerDelay').value);
            if(!token) return alert('Token seçin!');
            if(!chat) return alert('Chat ID girin!');
            if(isNaN(delay)||delay<1000||delay>30000) return alert('Delay 1000-30000 ms olmalı!');
            fetch('/api/create-spammer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({bot_token:token,chat_id:chat,message_index:msg?parseInt(msg):undefined,delay_ms:delay})})
            .then(r=>r.json()).then(d=>{if(d.success){refreshAll();setTimeout(()=>startSpam(d.spam_id),500);}else alert(d.message);});
        }
        
        function startSpam(id) {
            fetch('/api/start-spam',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({spam_id:id})})
            .then(r=>r.json()).then(d=>{if(d.success)refreshAll();else alert(d.message||'Hata!');});
        }
        
        function stopSpam(id) {
            fetch('/api/stop-spam',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({spam_id:id})})
            .then(r=>r.json()).then(d=>{if(d.success)refreshAll();else alert(d.message||'Hata!');});
        }
        
        function removeSpammer(id) {
            if(!confirm('Silinsin mi?')) return;
            fetch('/api/remove-spammer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({spam_id:id})})
            .then(()=>refreshAll());
        }
        
        function stopAll() {
            if(!confirm('Tümü durdurulsun mu?')) return;
            fetch('/api/stop-all',{method:'POST',headers:{'Content-Type':'application/json'}})
            .then(()=>refreshAll());
        }
        
        setInterval(refreshAll, 3000);
        refreshAll();
    </script>
</body>
</html>
'''

class BotSpammerSystem:
    def __init__(self):
        self.token_pool: List[str] = []
        self.message_pool: List[str] = []
        self.active_spammers: Dict[str, Dict] = {}
        self.bots: Dict[str, Client] = {}
        self.is_running = False
        self.spam_tasks: Dict[str, asyncio.Task] = {}
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.render_url = None
        self.load_data()
        self.get_render_url()
        
    def get_render_url(self):
        """Render URL'sini otomatik al"""
        try:
            self.render_url = os.environ.get('RENDER_EXTERNAL_URL')
            if not self.render_url:
                hostname = socket.gethostname()
                local_ip = socket.gethostbyname(hostname)
                self.render_url = f"http://{local_ip}:{os.environ.get('PORT', 5000)}"
            logger.info(f"Render URL: {self.render_url}")
        except Exception as e:
            logger.error(f"URL alma hatası: {e}")
            self.render_url = "http://localhost:5000"
            
    def load_data(self):
        try:
            with open('tokens.txt', 'r', encoding='utf-8') as f:
                self.token_pool = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            with open('tokens.txt', 'w', encoding='utf-8') as f:
                pass
            self.token_pool = []
            
        try:
            with open('messages.txt', 'r', encoding='utf-8') as f:
                self.message_pool = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            with open('messages.txt', 'w', encoding='utf-8') as f:
                pass
            self.message_pool = []
            
        try:
            with open('data.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.active_spammers = data.get('spammers', {})
        except FileNotFoundError:
            self.active_spammers = {}
            self.save_data()
            
    def save_data(self):
        with open('data.json', 'w', encoding='utf-8') as f:
            json.dump({'spammers': self.active_spammers}, f, indent=2, ensure_ascii=False)
            
    def add_token(self, token: str):
        if token not in self.token_pool:
            self.token_pool.append(token)
            with open('tokens.txt', 'a', encoding='utf-8') as f:
                f.write(f"{token}\n")
            return True
        return False
        
    def remove_token(self, token: str):
        if token in self.token_pool:
            self.token_pool.remove(token)
            with open('tokens.txt', 'w', encoding='utf-8') as f:
                for t in self.token_pool:
                    f.write(f"{t}\n")
            return True
        return False
        
    def add_message(self, message: str):
        if message not in self.message_pool:
            self.message_pool.append(message)
            with open('messages.txt', 'a', encoding='utf-8') as f:
                f.write(f"{message}\n")
            return True
        return False
        
    def remove_message(self, message: str):
        if message in self.message_pool:
            self.message_pool.remove(message)
            with open('messages.txt', 'w', encoding='utf-8') as f:
                for m in self.message_pool:
                    f.write(f"{m}\n")
            return True
        return False
        
    def add_spammer(self, bot_token: str, chat_id: str, message_index: int = None, delay_ms: int = 5000):
        spam_id = f"spam_{len(self.active_spammers) + 1}"
        self.active_spammers[spam_id] = {
            'bot_token': bot_token,
            'chat_id': chat_id,
            'message_index': message_index if message_index is not None else random.randint(0, len(self.message_pool)-1) if self.message_pool else 0,
            'delay_ms': delay_ms,
            'status': 'stopped',
            'started_at': None,
            'sent_count': 0
        }
        self.save_data()
        return spam_id
        
    def remove_spammer(self, spam_id: str):
        if spam_id in self.active_spammers:
            if spam_id in self.spam_tasks:
                self.spam_tasks[spam_id].cancel()
                del self.spam_tasks[spam_id]
            del self.active_spammers[spam_id]
            self.save_data()
            return True
        return False
        
    async def start_spam(self, spam_id: str):
        if spam_id not in self.active_spammers:
            return False
            
        if spam_id in self.spam_tasks:
            self.spam_tasks[spam_id].cancel()
            
        config = self.active_spammers[spam_id]
        config['status'] = 'running'
        config['started_at'] = datetime.now().isoformat()
        config['sent_count'] = 0
        self.save_data()
        
        self.spam_tasks[spam_id] = asyncio.create_task(self._spam_loop(spam_id))
        return True
        
    async def stop_spam(self, spam_id: str):
        if spam_id in self.active_spammers:
            self.active_spammers[spam_id]['status'] = 'stopped'
            self.save_data()
            if spam_id in self.spam_tasks:
                self.spam_tasks[spam_id].cancel()
                del self.spam_tasks[spam_id]
            return True
        return False
        
    async def _spam_loop(self, spam_id: str):
        config = self.active_spammers[spam_id]
        bot_token = config['bot_token']
        chat_id = config['chat_id']
        
        if bot_token not in self.bots:
            self.bots[bot_token] = Client(f"bot_{bot_token[:10]}", bot_token=bot_token)
            await self.bots[bot_token].start()
            
        bot = self.bots[bot_token]
        
        while config['status'] == 'running':
            try:
                if self.message_pool:
                    msg_index = config.get('message_index')
                    if msg_index is None or msg_index >= len(self.message_pool):
                        msg_index = random.randint(0, len(self.message_pool)-1)
                    message = self.message_pool[msg_index]
                else:
                    message = "Test mesajı"
                    
                # Typing efekti
                await bot.send_chat_action(chat_id, "typing")
                await asyncio.sleep(random.uniform(0.5, 2))
                    
                await bot.send_message(chat_id, message)
                config['sent_count'] = config.get('sent_count', 0) + 1
                self.save_data()
                
                delay = config.get('delay_ms', 5000) / 1000.0
                delay += random.uniform(-0.5, 0.5)
                if delay < 1: delay = 1
                await asyncio.sleep(delay)
                
            except Exception as e:
                logger.error(f"Spam hatası {spam_id}: {e}")
                await asyncio.sleep(5)
                
    async def stop_all(self):
        for spam_id in list(self.spam_tasks.keys()):
            await self.stop_spam(spam_id)
        for bot in self.bots.values():
            await bot.stop()
        self.bots.clear()
        self.is_running = False
        
    def get_stats(self):
        total_sent = sum(config.get('sent_count', 0) for config in self.active_spammers.values())
        return {
            'total_spammers': len(self.active_spammers),
            'active_spammers': sum(1 for config in self.active_spammers.values() if config['status'] == 'running'),
            'total_tokens': len(self.token_pool),
            'total_messages': len(self.message_pool),
            'total_sent': total_sent
        }

# Global sistem
spam_system = BotSpammerSystem()

# ============== 6 ADET KEEP ALIVE ==============
class KeepAliveManager:
    def __init__(self):
        self.running = True
        self.urls = []
        self.get_urls()
        
    def get_urls(self):
        """Render URL'lerini al"""
        base_url = spam_system.render_url or "http://localhost:5000"
        self.urls = [
            f"{base_url}/keep-alive-1",
            f"{base_url}/keep-alive-2",
            f"{base_url}/keep-alive-3",
            f"{base_url}/keep-alive-4",
            f"{base_url}/keep-alive-5",
            f"{base_url}/keep-alive-6"
        ]
        logger.info(f"6 Keep-alive URL: {self.urls}")
        
    def ping_all(self):
        """6 URL'yi de pingle"""
        for url in self.urls:
            try:
                response = requests.get(url, timeout=5)
                logger.info(f"Keep-alive ping: {url} - {response.status_code}")
            except Exception as e:
                logger.error(f"Keep-alive hatası {url}: {e}")
                
    def run(self):
        """Sürekli ping at"""
        while self.running:
            try:
                self.ping_all()
                time.sleep(25)
            except Exception as e:
                logger.error(f"Keep-alive döngü hatası: {e}")
                time.sleep(10)

# Keep-alive endpoint'leri (6 tane)
@app.route('/keep-alive-1')
def keep_alive_1():
    return "Alive 1!", 200

@app.route('/keep-alive-2')
def keep_alive_2():
    return "Alive 2!", 200

@app.route('/keep-alive-3')
def keep_alive_3():
    return "Alive 3!", 200

@app.route('/keep-alive-4')
def keep_alive_4():
    return "Alive 4!", 200

@app.route('/keep-alive-5')
def keep_alive_5():
    return "Alive 5!", 200

@app.route('/keep-alive-6')
def keep_alive_6():
    return "Alive 6!", 200

# Ana sayfa
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# API endpoint'leri
@app.route('/api/stats')
def api_stats():
    return jsonify(spam_system.get_stats())

@app.route('/api/tokens')
def api_tokens():
    return jsonify({'tokens': spam_system.token_pool})

@app.route('/api/messages')
def api_messages():
    return jsonify({'messages': spam_system.message_pool})

@app.route('/api/spammers')
def api_spammers():
    return jsonify({'spammers': spam_system.active_spammers})

@app.route('/api/add-token', methods=['POST'])
def api_add_token():
    data = request.json
    token = data.get('token', '').strip()
    if token:
        if spam_system.add_token(token):
            return jsonify({'success': True, 'message': 'Token eklendi'})
        return jsonify({'success': False, 'message': 'Token zaten mevcut'})
    return jsonify({'success': False, 'message': 'Geçersiz token'})

@app.route('/api/remove-token', methods=['POST'])
def api_remove_token():
    data = request.json
    token = data.get('token', '').strip()
    if token:
        if spam_system.remove_token(token):
            return jsonify({'success': True, 'message': 'Token silindi'})
        return jsonify({'success': False, 'message': 'Token bulunamadı'})
    return jsonify({'success': False, 'message': 'Geçersiz token'})

@app.route('/api/add-message', methods=['POST'])
def api_add_message():
    data = request.json
    message = data.get('message', '').strip()
    if message:
        if spam_system.add_message(message):
            return jsonify({'success': True, 'message': 'Mesaj eklendi'})
        return jsonify({'success': False, 'message': 'Mesaj zaten mevcut'})
    return jsonify({'success': False, 'message': 'Geçersiz mesaj'})

@app.route('/api/remove-message', methods=['POST'])
def api_remove_message():
    data = request.json
    message = data.get('message', '').strip()
    if message:
        if spam_system.remove_message(message):
            return jsonify({'success': True, 'message': 'Mesaj silindi'})
        return jsonify({'success': False, 'message': 'Mesaj bulunamadı'})
    return jsonify({'success': False, 'message': 'Geçersiz mesaj'})

@app.route('/api/create-spammer', methods=['POST'])
def api_create_spammer():
    data = request.json
    bot_token = data.get('bot_token', '').strip()
    chat_id = data.get('chat_id', '').strip()
    message_index = data.get('message_index')
    delay_ms = data.get('delay_ms', 5000)
    
    if not bot_token or not chat_id:
        return jsonify({'success': False, 'message': 'Bot token ve chat ID gereklidir'})
        
    if bot_token not in spam_system.token_pool:
        return jsonify({'success': False, 'message': 'Bot token token havuzunda değil'})
        
    spam_id = spam_system.add_spammer(bot_token, chat_id, message_index, delay_ms)
    return jsonify({'success': True, 'spam_id': spam_id})

@app.route('/api/start-spam', methods=['POST'])
def api_start_spam():
    data = request.json
    spam_id = data.get('spam_id')
    if not spam_id:
        return jsonify({'success': False, 'message': 'Spam ID gereklidir'})
        
    try:
        future = asyncio.run_coroutine_threadsafe(
            spam_system.start_spam(spam_id), 
            spam_system.loop
        )
        result = future.result(timeout=10)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/stop-spam', methods=['POST'])
def api_stop_spam():
    data = request.json
    spam_id = data.get('spam_id')
    if not spam_id:
        return jsonify({'success': False, 'message': 'Spam ID gereklidir'})
        
    try:
        future = asyncio.run_coroutine_threadsafe(
            spam_system.stop_spam(spam_id),
            spam_system.loop
        )
        result = future.result(timeout=10)
        return jsonify({'success': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/remove-spammer', methods=['POST'])
def api_remove_spammer():
    data = request.json
    spam_id = data.get('spam_id')
    if not spam_id:
        return jsonify({'success': False, 'message': 'Spam ID gereklidir'})
        
    if spam_system.remove_spammer(spam_id):
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Spammer bulunamadı'})

@app.route('/api/stop-all', methods=['POST'])
def api_stop_all():
    try:
        future = asyncio.run_coroutine_threadsafe(
            spam_system.stop_all(),
            spam_system.loop
        )
        future.result(timeout=10)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Flask'ı çalıştır
def run_flask():
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

if __name__ == '__main__':
    # Keep-alive manager'ı başlat
    keep_alive = KeepAliveManager()
    keep_alive_thread = threading.Thread(target=keep_alive.run, daemon=True)
    keep_alive_thread.start()
    logger.info("6 adet keep-alive başlatıldı!")
    
    # Flask'ı ayrı thread'de çalıştır
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    # Ana döngü
    try:
        spam_system.loop.run_forever()
    except KeyboardInterrupt:
        logger.info("Kapatılıyor...")
        keep_alive.running = False
        spam_system.loop.run_until_complete(spam_system.stop_all())
        spam_system.loop.close()