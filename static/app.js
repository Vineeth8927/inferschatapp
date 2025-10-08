// static/app.js
const room = 'default';
const wsUrl = (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws/' + room;
const ws = new WebSocket(wsUrl);

const chatEl = document.getElementById('chat');
const micBtn = document.getElementById('mic');
const sendBtn = document.getElementById('send');
const textInput = document.getElementById('text');
const statusEl = document.getElementById('status');

let recognition = null;
let recognizing = false;

function appendMsg(sender, text, meta) {
  const div = document.createElement('div');
  div.className = 'msg ' + (sender === 'assistant' ? 'assistant' : 'user');
  const date = new Date();
  div.textContent = `[${date.toLocaleTimeString()}] ${sender}: ${text}`;
  if (meta) {
    const metaDiv = document.createElement('div');
    metaDiv.style.fontSize = '12px';
    metaDiv.style.color = '#666';
    metaDiv.textContent = JSON.stringify(meta);
    div.appendChild(metaDiv);
  }
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

ws.addEventListener('open', () => {
  statusEl.textContent = 'Status: connected';
});

ws.addEventListener('message', ev => {
  try {
    const d = JSON.parse(ev.data);
    if (d.type === 'history') {
      d.messages.forEach(m => appendMsg(m.sender, m.text, m.metadata));
    } else if (d.type === 'message') {
      appendMsg(d.message.sender, d.message.text, d.message.metadata);
    }
  } catch (e) { console.error(e); }
});

ws.addEventListener('close', () => statusEl.textContent = 'Status: disconnected');

sendBtn.addEventListener('click', async () => {
  const txt = textInput.value.trim();
  if (!txt) return;
  textInput.value = '';
  appendMsg('user', txt);
  await fetch('/api/chat', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ roomId: room, userId: 'web-user', input: txt }) });
});


// Setup Web Speech API if available
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
  const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
  recognition = new Rec();
  recognition.lang = 'en-US';
  recognition.interimResults = true;
  recognition.maxAlternatives = 1;

  recognition.onstart = () => {
    recognizing = true;
    micBtn.textContent = '🎤 Listening...';
    statusEl.textContent = 'Status: listening';
  };
  recognition.onend = () => {
    recognizing = false;
    micBtn.textContent = '🎤 Start';
    statusEl.textContent = 'Status: idle';
  };
  recognition.onresult = (event) => {
    let interim = '';
    let final = '';
    for (let i=0;i<event.results.length;i++) {
      if (event.results[i].isFinal) final += event.results[i][0].transcript;
      else interim += event.results[i][0].transcript;
    }
    textInput.value = final || interim;
    if (final) {
      // auto-send final transcript
      appendMsg('user', final);
      fetch('/api/chat', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ roomId: room, userId: 'web-user', input: final }) });
      textInput.value = '';
    }
  };

  micBtn.addEventListener('click', () => {
    if (recognizing) recognition.stop();
    else recognition.start();
  });
} else {
  micBtn.disabled = true;
  micBtn.textContent = '🎤 Unsupported';
  statusEl.textContent = 'Status: SpeechRecognition unsupported — use text input';
}
