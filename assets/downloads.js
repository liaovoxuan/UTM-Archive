'use strict';
// Keep routing independent of language, URL parameters and saved preferences.
(function(root,factory){
  if(typeof module==='object'&&module.exports){module.exports=factory;return;}
  const router=factory({mirror:root.UTM_DOWNLOAD_MIRROR,fetchImpl:root.fetch.bind(root),
    changed:()=>document.dispatchEvent(new Event('utm:downloadsourcechange'))});
  root.UTM_DOWNLOADS=router;
  const select=document.getElementById('download-source');
  function render(){
    const {t}=root.UTM_I18N,state=router.state();
    select.value=state.source;select.disabled=state.locked||state.status==='checking';
    const text=state.status==='checking'?'正在识别 IP 地区…':state.country==='CN'?'中国大陆 IP · 已锁定 Gitee':!state.country?'地区识别暂不可用 · 使用 Gitee':'已识别非中国大陆 IP · 可选择下载源';
    document.getElementById('download-source-status').textContent=t(text);
    for(const link of document.querySelectorAll('[data-download-checksums]')){
      const href=router.checksums();
      if(href){link.href=href;link.removeAttribute('aria-disabled');}
      else{link.removeAttribute('href');link.setAttribute('aria-disabled','true');}
      link.referrerPolicy='no-referrer';
    }
  }
  select.addEventListener('change',()=>router.choose(select.value));
  document.addEventListener('utm:downloadsourcechange',render);
  document.addEventListener('utm:languagechange',render);
  render();void router.initialize();
})(globalThis,function createDownloadRouter({mirror,fetchImpl,timeoutMs=10000,changed=()=>{}}){
  let state={status:'checking',country:null,source:'gitee',locked:true},pending;
  const countries=new Set('AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW'.split(' '));
  const validPath=path=>typeof path==='string'&&/^downloads\/[a-z0-9][a-z0-9._-]*\.zip$/.test(path);
  function snapshot(){return {...state};}
  function finish(country){
    const code=typeof country==='string'?country.toUpperCase():null;
    const known=countries.has(code)?code:null;
    state={status:'ready',country:known,source:known&&known!=='CN'?'github':'gitee',locked:!known||known==='CN'};
    changed();return snapshot();
  }
  async function lookup(url,parse){
    const controller=new AbortController();let timer;
    try{
      const job=fetchImpl(url,{mode:'cors',credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store',signal:controller.signal})
        .then(response=>{if(!response.ok)throw Error('Country lookup failed');return response.json();});
      const data=await Promise.race([job,new Promise((_,reject)=>{timer=setTimeout(()=>{controller.abort();reject(Error('Country lookup timed out'));},timeoutMs);})]);
      const country=parse(data);
      if(typeof country!=='string'||!countries.has(country.toUpperCase()))throw Error('Invalid country code');
      return country.toUpperCase();
    }finally{clearTimeout(timer);controller.abort();}
  }
  function initialize(){
    if(pending)return pending;
    pending=(async()=>{
      if(!mirror?.geolocationEnabled||typeof fetchImpl!=='function')return finish(null);
      for(const [url,parse] of [
        ['https://api.country.is/',data=>data?.country],
        ['https://api.ipquery.io/?format=json',data=>data?.location?.country_code]
      ]){
        try{return finish(await lookup(url,parse));}catch{/* Stay on Gitee if both services fail. */}
      }
      return finish(null);
    })();return pending;
  }
  function choose(source){
    if(state.status!=='ready'||state.locked||!['gitee','github'].includes(source))return false;
    state={...state,source};changed();return true;
  }
  function mirrored(path,revision=mirror?.revision){
    if(!/^https:\/\/gitee\.com\/[a-z0-9_-]+\/[a-z0-9_-]+$/i.test(mirror?.repository||'')||!/^[a-f0-9]{40}$/.test(revision||''))return null;
    return mirror.repository+'/raw/'+revision+'/'+path;
  }
  function href(item){
    if(state.status!=='ready'||!validPath(item?.download)||item.status==='blocked')return null;
    if(state.source==='github')return item.download;
    const verified=mirror?.files?.[item.download];
    if(!verified||verified.sha256!==item.sha256)return null;
    return mirrored(item.download,verified.revision||mirror.revision);
  }
  function checksums(){
    if(state.status!=='ready')return null;
    return state.source==='github'?'downloads/SHA256SUMS.txt':mirrored('downloads/SHA256SUMS.txt');
  }
  return {initialize,choose,href,checksums,state:snapshot};
});
