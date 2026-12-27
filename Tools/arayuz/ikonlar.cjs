// Arayüz görsellerini SVG'den PNG'ye çevirir. Çalıştırma: node Tools/arayuz/ikonlar.cjs
const {chromium}=require('playwright'); const fs=require('fs'),path=require('path'); const cik=path.join(__dirname,'../../Assets/Resources/Arayuz');
const S='stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none"', F='fill="#fff"';
const I={ // 100×100, beyaz; renk oyunda verilir
ikon_gozluk:`<path d="M6 38h88" ${S}/><path d="M12 40h32c2 16-4 28-16 28S10 56 12 40zM56 40h32c2 16-4 28-16 28S54 56 56 40z" ${F}/>`,
ikon_goz:`<path d="M8 50c22-34 62-34 84 0-22 34-62 34-84 0z" ${S}/><circle cx="50" cy="50" r="15" ${F}/>`,
ikon_cay:`<path d="M30 14c-3 20 8 26 8 34s-10 14-8 30h40c2-16-8-22-8-30s11-14 8-34z" ${F}/><path d="M18 88h64" ${S}/>`,
ikon_simsek:`<path d="M58 6L22 56h24l-6 38 38-52H52z" ${F}/>`,
ikon_duraklat:`<rect x="24" y="18" width="18" height="64" rx="7" ${F}/><rect x="58" y="18" width="18" height="64" rx="7" ${F}/>`,
ikon_telefon:`<rect x="28" y="8" width="44" height="84" rx="10" ${S}/><path d="M44 80h12" ${S}/>`,
ikon_kos:`<circle cx="62" cy="16" r="10" ${F}/><path d="M56 32L40 56l18 12-4 24M40 56L24 74H10M34 38l20-8 14 16 16 2" ${S}/>`,
ikon_gaz:`<path d="M50 14v62M24 42l26-28 26 28" ${S} style="stroke-width:12"/>`,
ikon_fren:`<rect x="22" y="22" width="56" height="56" rx="12" ${F}/>`,
ikon_korna:`<path d="M10 40v20h16l34 20V20L26 40z" ${F}/><path d="M72 36c8 8 8 20 0 28M82 24c16 14 16 38 0 52" ${S}/>`,
ikon_kapi:`<path d="M44 14H20v72h24M44 50h42M68 30l20 20-20 20" ${S}/>`,
ikon_hedef:`<path d="M50 94C30 66 20 54 20 38a30 30 0 0160 0c0 16-10 28-30 56z" ${F}/><circle cx="50" cy="38" r="12" fill="#17213f"/>`,
ikon_ok:`<path d="M50 6l32 82-32-18-32 18z" ${F} stroke="#fff" stroke-width="5" stroke-linejoin="round"/>`,
ikon_carpi:`<path d="M22 22l56 56M78 22L22 78" ${S} style="stroke-width:14"/>`,
ikon_canta:`<rect x="12" y="32" width="76" height="52" rx="10" ${F}/><path d="M36 30V18h28v12" ${S}/>`,
ikon_banka:`<path d="M50 8L8 34h84zM8 82h84v10H8zM18 40h12v36H18zM44 40h12v36H44zM70 40h12v36H70z" ${F}/>`,
ikon_araba:`<path d="M8 66V52l12-4 12-20h34l16 20 12 6v12z" ${F}/><circle cx="28" cy="68" r="11" ${F} stroke="#fff"/><circle cx="74" cy="68" r="11" ${F}/><circle cx="28" cy="68" r="5" fill="#17213f"/><circle cx="74" cy="68" r="5" fill="#17213f"/>`,
ikon_konus:`<path d="M12 18h76v50H48L28 88V68H12z" ${F} stroke="#fff" stroke-width="6" stroke-linejoin="round"/>`,
ikon_ay:`<path d="M66 10a42 42 0 1022 60A36 36 0 0166 10z" ${F}/>`,
ikon_tabak:`<circle cx="50" cy="50" r="30" ${S}/><circle cx="50" cy="50" r="14" ${F}/><path d="M8 20v60M92 20v60" ${S}/>`,
ikon_simit:`<circle cx="50" cy="50" r="28" ${S} style="stroke-width:20"/>`,
ikon_para:`<rect x="6" y="24" width="88" height="52" rx="9" ${S}/><circle cx="50" cy="50" r="12" ${F}/>`,
ikon_makas:`<circle cx="24" cy="26" r="12" ${S}/><circle cx="24" cy="74" r="12" ${S}/><path d="M34 34l54 40M34 66l54-40" ${S}/>`,
ikon_kamera:`<path d="M8 28h22l8-12h24l8 12h22v54H8z" ${F}/><circle cx="50" cy="54" r="16" fill="#17213f"/>`,
ikon_zar:`<rect x="14" y="14" width="72" height="72" rx="14" ${F}/><g fill="#17213f"><circle cx="33" cy="33" r="7"/><circle cx="67" cy="67" r="7"/><circle cx="50" cy="50" r="7"/></g>`,
ikon_yildizlar:Array.from({length:12},(_,i)=>{const a=i*Math.PI/6,x=50+38*Math.sin(a),y=50-38*Math.cos(a);let p='';for(let k=0;k<10;k++){const r=k%2?3.4:8,b=k*Math.PI/5;p+=(k?'L':'M')+(x+r*Math.sin(b)).toFixed(1)+' '+(y-r*Math.cos(b)).toFixed(1)}return `<path d="${p}z" ${F}/>`}).join(''),
};
const D=(n)=>{const c=[[50,50],[27,27],[73,73],[73,27],[27,73],[27,50],[73,50]],k={1:[0],2:[1,2],3:[0,1,2],4:[1,2,3,4],5:[0,1,2,3,4],6:[1,2,3,4,5,6]}[n];return `<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#fffdf6"/><stop offset="1" stop-color="#e9dfc9"/></linearGradient></defs><rect x="6" y="6" width="88" height="88" rx="20" fill="url(#g)" stroke="#b9ab8c" stroke-width="3"/>`+k.map(i=>`<circle cx="${c[i][0]}" cy="${c[i][1]}" r="${n==1?13:8.5}" fill="${n==1?'#d7263d':'#1d2433'}"/>`).join('')};
for(let i=1;i<=6;i++) I['zar_'+i]=D(i);
const O={ kutu:[128,`<rect x="1" y="1" width="126" height="126" rx="34" ${F}/>`,128], kutu_kucuk:[40,`<rect width="40" height="40" rx="12" ${F}/>`,40], daire:[256,`<circle cx="128" cy="128" r="126" ${F}/>`,256], halka:[256,`<circle cx="128" cy="128" r="117" fill="none" stroke="#fff" stroke-width="16"/>`,256], gecis:[256,`<defs><linearGradient id="g"><stop stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".82"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect width="256" height="256" fill="url(#g)"/>`,256] };
(async()=>{const b=await chromium.launch();const p=await b.newPage();
 const ciz=async(ad,vb,ic,px)=>{await p.setViewportSize({width:px,height:px});await p.setContent(`<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="${px}" height="${px}" viewBox="0 0 ${vb} ${vb}">${ic}</svg>`);await p.screenshot({path:path.join(cik,ad+'.png'),omitBackground:true})};
 for(const k in I) await ciz(k,100,I[k],k.startsWith('zar')?256:160); for(const k in O) await ciz(k,O[k][0],O[k][1],O[k][2]);
 // toplu önizleme
 await p.setViewportSize({width:1280,height:560}); await p.setContent(`<body style="background:#1d2b4f;margin:8px">`+[...Object.keys(I),...Object.keys(O)].map(k=>`<div style="display:inline-block;width:100px;color:#fff;font:10px sans-serif;text-align:center"><img width=70 src="data:image/png;base64,${fs.readFileSync(path.join(cik,k+'.png')).toString('base64')}"><br>${k}</div>`).join('')); await p.screenshot({path:process.argv[2]||'/tmp/ikon.png'}); await b.close()})();
