"""Senaryodaki repliklerin yerel seslendirmesi (VoxCPM2, Apache-2.0). Kullanım: python seslendir.py ref | hepsi [ses adları...]
Önce her karaktere bir referans ses tasarlanır; sonra bütün replikleri o sesle, repliğin duygusuyla üretilir. Hazır dosyalar atlanır."""
import json,os,sys,time,random,numpy as np,torch,soundfile as sf
K=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); HAM=os.environ.get('HAM','/tmp/ses_ham'); os.makedirs(HAM,exist_ok=True)
torch.set_num_threads(int(os.environ.get('IS','3')))
G="ordinary person, not an actor, unscripted everyday talk, relaxed and slightly mumbled, natural pauses, recorded on a phone in a room"
SES={
'orhan':(f"A Turkish man of 48, warm husky chesty low voice, tired, {G}","Ya şimdi bak... sabah beşte kalkıyosun, akşam eve geliyosun, bitmişsin zaten. Ondan sonra... ne bileyim işte, bi çay içip yatıyosun."),
'emre':(f"A Turkish teenage boy of 19, light youthful male voice, quick lazy street-casual speech, {G}","Dayı ben de onu diyorum işte. Şimdi gitsek yarım saatte geliriz, valla bak. Annem de bi şey demez."),
'halime':(f"An elderly Turkish woman of 72, soft slightly shaky grandmotherly voice, affectionate, {G}","Ay oğlum gel otur şöyle. Çorba koydum ben sana, soğumasın. Dizlerim de ağrıyo bugün, hava mı dönecek ne."),
'nurten':(f"A Turkish housewife of 50, calm warm alto voice, a little tired, {G}","Ben de sabah pazara çıktım, her şey ateş pahası. Neyse, aldım bi şeyler işte. Akşama gelin, beraber yeriz."),
'saban':(f"A Turkish man of 55, nasal hesitant mid-pitched voice, beating around the bush, {G}","Şimdi... nasıl desem sana. Yani benim bi suçum yok aslında, ama gene de sen bi sor istersen. Bilmiyom ben."),
'rifat':(f"A Turkish coffeehouse owner of 60, deep gravelly dry smoker's voice, slow and deadpan, {G}","Çay koydum. Şeker de orda. Kapıyı kapatın, soğuk giriyo içeri. Kaç kere dedim."),
'nevzat':(f"A Turkish old man of 74, thin raspy old voice, very sure of himself, unhurried, {G}","Ben sana diyeyim... o iş öyle olmaz. Bizim zamanımızda gazetede yazdıydı. Sen genceciksin, bilmezsin tabi."),
'kadir':(f"A Turkish grocer of 52, bright friendly round tenor voice, chatty, {G}","Abi hoş geldin, buyur. Ekmek yeni geldi, sıcak daha. Peynir de var, bak tadına istersen, çekinme."),
'tayfun':(f"A Turkish estate agent of 35, smooth quick smooth-talking baritone, friendly, {G}","Abi şimdi bak, orası çok değerlenecek. Metro geliyo diyolar. Yani ben sana kötü bi şey der miyim?"),
'bulent':(f"A Turkish taxi driver of 45, hoarse weary mid-low voice, dry humour, {G}","Abi sabahtan beri köprüdeyim ya. Bi müşteri aldım, o da yanlış tarafa gidiyomuş. Neyse, ekmek parası."),
'mujgan':(f"A Turkish neighbour lady of 62, high sweet nosy sing-song voice, gossipy, {G}","Ay ben karışmam kimseye ama... dün gece bi araba geldi, siyah. Kim indi göremedim valla, perde vardı."),
'sercan':(f"A Turkish barber of 28, lively youthful baritone, playful, {G}","Abi hiç kımıldama, iki dakikaya bitiyo. Dün maçı izledin mi sen? Ben yarısında uyumuşum ya."),
'polis':(f"A Turkish traffic policeman of 38, calm neutral clear baritone, {G}","İyi günler. Ruhsatı da alabilir miyim? Tamam, bi dakika bekleyin burda, hemen geliyorum."),
'gumruk':(f"A Turkish customs officer of 50, flat bored nasal low voice, {G}","Sıradaki. Evet, pasaportlar. Bagajı açın. Tamam, kapatabilirsiniz. Devam edin."),
'melisa':(f"A 17 year old girl raised in Germany speaking Turkish with a soft German accent, gentle breathy young female voice, {G}","Ben de bilmiyorum ki baba. Okuldan geldim, biraz uyudum. Sonra şey yaptım... nasıl diyim, ödev işte."),
'dilara':(f"A 24 year old woman raised in Cologne speaking Turkish with a German accent, slightly low vocal-fry young female voice, fast and casual, {G}","Abi ben de öyle dedim işte. Sonra kız bana baktı böyle, ben de baktım. Neyse, egal. Eve geldim, uyudum."),
'cenk':(f"A Turkish man of 33, soft dry clear mid-low voice, patient, understated, {G}","Ya ben de sabah erkenden gittim işte. Sıra vardı, bekledim. Sonra dediler ki yarın gel. Tamam dedim, yarın gelirim."),
'krueger':("A German office lady of 55, crisp polite friendly clear female voice, on the telephone, ordinary person, natural","Guten Tag, ich rufe nur kurz wegen Ihrer Unterlagen an. Ja, genau. Das schauen wir uns dann in Ruhe an, kein Problem."),
}
def kirp(w,sr):
    """Baş ve sondaki sessizliği at, 12 ms yumuşat, -19 dB RMS'e getir."""
    e=np.sqrt(np.convolve(w**2,np.ones(int(sr*.02))/int(sr*.02),'same')); esik=max(e.max()*.03,1e-4); i=np.where(e>esik)[0]
    if len(i)==0: return w
    w=w[max(0,i[0]-int(sr*.05)):min(len(w),i[-1]+int(sr*.13))].copy(); n=int(sr*.012); w[:n]*=np.linspace(0,1,n); w[-n:]*=np.linspace(1,0,n)
    a=w[np.abs(w)>esik]; w*=10**(-19/20)/max(1e-5,np.sqrt((a**2).mean())); p=np.abs(w).max(); return np.tanh(w/.95)*.95 if p>.95 else w
def satirlar():
    d=json.load(open(K+'/Assets/Resources/Data/diyalog.json')); r=[]
    for s in d['sohbetler']: r+=[(a['ses'],a['k'],a['m'],a.get('duygu','')) for a in s['adimlar'] if a.get('m')]
    return r+[(l['ses'],l['k'],l['m'],l.get('duygu','')) for l in d['laflar']]
if __name__=='__main__':
    from voxcpm import VoxCPM
    m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False); sr=m.tts_model.sample_rate
    if sys.argv[1]=='ref':
        for k,(t,x) in SES.items():
            for n in range(int(os.environ.get('ADAY','2'))):
                y=f"{HAM}/ref_{k}_{n}.wav"
                if os.path.exists(y): continue
                torch.manual_seed(100+n*7+len(k)); t0=time.time(); w=m.generate(text=f"({t}){x}",cfg_value=2.0,inference_timesteps=10); sf.write(y,kirp(w,sr),sr); print(k,n,round(len(w)/sr,1),'sn',round(time.time()-t0),'sn sürdü',flush=True)
    else:
        sec=json.load(open(f"{HAM}/secim.json")) if os.path.exists(f"{HAM}/secim.json") else {}; ist=set(sys.argv[2:]); tohum=int(os.environ.get('TOHUM','1'))
        for i,(ad,k,x,dy) in enumerate(satirlar()):
            y=f"{HAM}/{ad}.wav"
            if ist and ad not in ist or not ist and os.path.exists(y): continue
            torch.manual_seed(tohum*1000+i); t0=time.time()
            w=m.generate(text=f"({dy}, natural everyday talk){x}",reference_wav_path=f"{HAM}/ref_{k}_{sec.get(k,0)}.wav",cfg_value=2.0,inference_timesteps=10); sf.write(y,kirp(w,sr),sr); print(i,ad,round(len(w)/sr,1),'sn',round(time.time()-t0),'sürdü',flush=True)
    print('BITTI',flush=True)
