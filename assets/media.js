'use strict';
(() => {
  const data=window.UTM_MEDIA_SOURCES;
  const language=()=>window.UTM_I18N?.language==='en'?'en':'zh';
  const localized=(item,key)=>language()==='en'?(item[key+'En']||item[key]):item[key];
  const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const sources=new Map(data.sources.map(s=>[s.id,s]));
  function source(id){
    const s=sources.get(id);
    return {...s,title:localized(s,'title'),description:localized(s,'description'),provider:localized(s,'provider'),url:language()==='en'?s.hrefEn:s.href};
  }
  function pageURL(group,architecture){
    const params=new URLSearchParams({lang:language()});
    if(['aarch64','x86_64'].includes(architecture))params.set('arch',architecture);
    return 'media.html?'+params.toString()+'#'+group;
  }
  function forPackage(p){
    if(!p||p.status==='blocked')return null;
    let ids=[],group='',notice='',directCard=true;
    if(p.id==='windows-10-arm64'){
      ids=['windows10'];group='windows';directCard=false;
      notice=language()==='en'?'Microsoft’s public Windows 10 ISO page lists x86/x64 media. Do not use an x64 ISO with this ARM64 preset. Only use matching ARM64 media if Microsoft makes it available; Windows 11 ARM64 has its own official page.':'微软公开的 Windows 10 ISO 页面列出 x86 / x64 介质，不能用 x64 ISO 替代此 ARM64 模板所需镜像。只有微软提供匹配 ARM64 介质时才使用；Windows 11 ARM64 有独立官方入口。';
    }else if(p.id==='windows-10-x86_64'){
      ids=['windows10'];group='windows';
    }else if(p.id.startsWith('windows-11-')&&['aarch64','x86_64'].includes(p.architecture)){
      ids=[p.architecture==='aarch64'?'windows11-arm64':'windows11-x64'];group='windows';
    }else if(p.id==='macos-12-plus-apple-aarch64'){
      ids=['apple-ipsw'];group='apple';
    }else if(p.family==='Linux'){
      ids=['ustc'];group='linux';
    }else if(p.family==='macOS'&&p.architecture==='x86_64'){
      const v=/^(?:os-x|macos)-(\d+)(?:-(\d+))?/.exec(p.id);
      if(v&&(Number(v[1])>=11||(Number(v[1])===10&&Number(v[2])>=13))){ids=['apple-installers'];group='apple';}
    }
    if(!ids.length)return null;
    return {group,notice,directCard,sources:ids.map(source),page:pageURL(group,p.architecture),domesticPage:p.family==='Linux'?pageURL('domestic',p.architecture):null};
  }
  window.UTM_MEDIA={forPackage,pageURL,source};

  const root=document.getElementById('media-content');
  if(!root)return;
  const arch=document.getElementById('media-architecture');
  const requested=new URLSearchParams(location.search).get('arch');
  arch.value=['aarch64','x86_64'].includes(requested)?requested:'all';
  function render(){
    const {t,format}=window.UTM_I18N;
    let total=0;
    for(const group of data.groups){
      const section=document.getElementById(group.id);
      const rows=data.sources.filter(s=>s.group===group.id&&(arch.value==='all'||s.architectures.includes(arch.value)));
      total+=rows.length;section.hidden=rows.length===0;
      section.querySelector('[data-source-title]').textContent=localized(group,'title');
      section.querySelector('[data-source-description]').textContent=localized(group,'description');
      section.querySelector('.source-grid').innerHTML=rows.map(s=>{
        const item=source(s.id),kind={official:'官方来源',mirror:'中科大镜像',index:'第三方索引'}[s.kind];
        const labels=s.architectures.map(a=>a==='aarch64'?'ARM64':a==='x86_64'?'x86_64':'x86');
        return `<article class="source-card" data-source-id="${esc(s.id)}"><div class="source-card-top"><span class="source-kind ${esc(s.kind)}">${esc(t(kind))}</span><span class="source-architectures">${esc(labels.join(' / '))}</span></div><h3>${esc(item.title)}</h3><p>${esc(item.description)}</p><div class="source-card-bottom"><span>${esc(item.provider)}</span><a class="source-action" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer" aria-label="${esc(item.title+' · '+t('打开来源页面（新窗口）'))}">${esc(t('前往来源页面'))}<span aria-hidden="true"> ↗</span></a></div></article>`;
      }).join('');
    }
    document.getElementById('media-result').textContent=format('显示 {count} 个镜像来源',{count:total});
  }
  arch.addEventListener('change',()=>{
    const url=new URL(location.href);
    if(arch.value==='all')url.searchParams.delete('arch');else url.searchParams.set('arch',arch.value);
    history.replaceState(null,'',url);render();
  });
  document.addEventListener('utm:languagechange',render);
  render();
})();
