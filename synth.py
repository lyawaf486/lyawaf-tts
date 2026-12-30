import json, os, time, html, requests
KEY=os.environ['AZURE_SPEECH_KEY']; REG=os.environ['AZURE_SPEECH_REGION']
VOICE=os.environ.get('VOICE','ar-SA-ZariyahNeural'); RATE=os.environ.get('RATE','-15%')
ONLY=[x.strip() for x in os.environ.get('ONLY','').split(',') if x.strip()]
URL=f'https://{REG}.tts.speech.microsoft.com/cognitiveservices/v1'
H={'Ocp-Apim-Subscription-Key':KEY,'Content-Type':'application/ssml+xml',
   'X-Microsoft-OutputFormat':'audio-24khz-96kbitrate-mono-mp3','User-Agent':'lyawaf-audio'}
def ssml(parts):
    body=''
    for kind,txt in parts:
        t=html.escape(txt)
        if kind=='H': body+=f'<prosody rate="-25%" pitch="-2%">{t}</prosody><break time="1200ms"/>'
        else: body+=f'{t}<break time="800ms"/>'
    return (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ar-SA">'
            f'<voice name="{VOICE}"><prosody rate="{RATE}">{body}</prosody></voice></speak>')
def say(parts):
    for a in range(5):
        r=requests.post(URL,headers=H,data=ssml(parts).encode('utf-8'),timeout=120)
        if r.status_code==200: return r.content
        print('retry',r.status_code); time.sleep(5*(a+1))
    r.raise_for_status()
book=json.load(open('book.json',encoding='utf-8'))
os.makedirs('out',exist_ok=True)
for sec in book:
    if ONLY and sec['id'] not in ONLY: continue
    chunks=[]; cur=[('H',sec['title'])]; n=len(sec['title'])
    for k,t in sec['items']:
        if n+len(t)>2500 and cur: chunks.append(cur); cur=[]; n=0
        cur.append((k,t)); n+=len(t)
    if cur: chunks.append(cur)
    audio=b''.join(say(c) for c in chunks)
    open(f"out/{sec['id']}.mp3",'wb').write(audio); print(sec['id'],len(audio))
