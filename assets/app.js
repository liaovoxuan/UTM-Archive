'use strict';
(() => {
const catalog=window.UTM_CATALOG?.items||[];
const {t,english,format}=window.UTM_I18N;
const el=id=>document.getElementById(id);
const esc=text=>String(text??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const archName=value=>t({aarch64:'ARM64',x86_64:'x86_64',i386:'x86 · 32 位',ppc:'PowerPC',m68k:'M68K'}[value]||value);
const cores=count=>window.UTM_I18N.language==='en'?`${count} ${count===1?'core':'cores'}`:`${count} 核`;
const symbols={Windows:'⊞',Linux:'>_',macOS:'◫',BSD:'⌁'};
const compact=bytes=>bytes<1024?`${bytes} B`:bytes<1048576?`${(bytes/1024).toFixed(1)} KB`:`${(bytes/1048576).toFixed(1)} MB`;
let family='all',activeDetail=null;
const counts=catalog.reduce((out,p)=>{out[p.family]=(out[p.family]||0)+1;return out;},{all:catalog.length});
document.querySelectorAll('[data-count]').forEach(node=>node.textContent=counts[node.dataset.count]||0);
el('total-count').textContent=catalog.length;
function downloadLink(p,withLabel=true){
 const router=window.UTM_DOWNLOADS,href=router.href(p);
 if(!href)return `<span class="download-disabled">${t(router.state().status==='checking'?'正在选择下载源…':'Gitee 镜像待同步')}</span>`;
 const label=withLabel?` aria-label="${esc(format('下载 {name} {arch} 配置',{name:t(p.name),arch:archName(p.architecture)}))}"`:'';
 const external=router.state().source==='gitee'?' target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer"':'';
 return `<a class="download-button" href="${esc(href)}" download${external}${label}>${t(p.delivery==='local-creation'?'下载创建包':'下载配置')} · ${compact(p.bytes)}</a>`;
}
function renderRequirements(p){
 if(!p.minimumHost)return '';
 const host=`<p class="package-delivery">${esc(format('使用要求：{requirements}',{requirements:p.minimumHost}))}</p>`;
 const usage=p.id==='linux-generic-apple-aarch64'?`<p class="detail-note">${esc(t('自备 ARM64 UEFI Linux ISO。解压后双击 .utm 导入；128 GiB 是虚拟容量，空盘文件约 4 MiB，随写入增长。安装后弹出 ISO，保留系统盘和 EFI。'))}</p>`:'';
 return host+usage+(p.requirements||[]).map(text=>`<p class="detail-note">${esc(t(text))}</p>`).join('');
}
function render(){
 const query=el('search').value.trim().toLowerCase(),architecture=el('architecture').value,status=el('status').value,backend=el('backend').value;
 const items=catalog.filter(p=>(family==='all'||p.family===family)&&(backend==='all'||(backend==='apple'?p.backend==='Apple Virtualization':p.backend.startsWith('QEMU')))&&(architecture==='all'||p.architecture===architecture)&&(status==='all'||p.status===status)&&(!query||`${p.name} ${english(p.name)} ${p.id} ${p.family} ${p.backend} ${p.architecture} ${archName(p.architecture)} ${(p.aliases||[]).join(' ')}`.toLowerCase().includes(query)));
 el('result-count').textContent=format('显示 {count} 个配置',{count:items.length})+(family==='all'?'':` · ${family==='macOS'?t('Mac 系统'):family}`);
 el('empty').hidden=items.length!==0;
 el('results').innerHTML=items.map(p=>`<article class="package-card"><div class="package-heading"><div class="os-icon ${esc(p.family)}" aria-hidden="true">${symbols[p.family]||'▤'}</div><div><h3>${esc(t(p.name))}</h3><p class="package-subtitle">${esc(archName(p.architecture))} / ${esc(p.backend)}</p></div></div>${p.delivery==='local-creation'?`<p class="package-delivery">${t('本机创建 · 不含磁盘')}</p>`:''}<p class="package-description">${esc(t(p.description))}</p>${renderRequirements(p)}<div class="package-specs"><span>${p.memoryMiB>=1024?`${p.memoryMiB/1024} GB`:`${p.memoryMiB} MB`} ${t('内存')}</span><span>${cores(p.cores)}</span><span>${p.diskBytes/1073741824} GiB ${t(p.delivery==='local-creation'?'本机空盘':'空盘')}</span></div><p class="package-status ${esc(p.status)}">${esc(t(p.statusText))}</p><div class="package-actions"><button type="button" class="detail-button" data-detail="${esc(p.id)}" aria-label="${esc(format('查看 {name} {arch} 详情',{name:t(p.name),arch:archName(p.architecture)}))}">${t('查看详情')}</button>${p.download?`${downloadLink(p)}`:`<span class="download-disabled">${t('暂停下载')}</span>`}</div></article>`).join('');
}
document.querySelectorAll('.family').forEach(button=>button.addEventListener('click',()=>{family=button.dataset.family;document.querySelectorAll('.family').forEach(node=>{node.classList.toggle('active',node===button);node.setAttribute('aria-pressed',node===button?'true':'false');});render();}));
el('filters').addEventListener('submit',e=>e.preventDefault());
['search','architecture','backend','status'].forEach(id=>el(id).addEventListener(id==='search'?'input':'change',render));
el('reset').addEventListener('click',()=>{el('filters').reset();document.querySelector('[data-family="all"]').click();el('search').focus();});
document.addEventListener('keydown',event=>{if(event.key==='/'&&!['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName)&&!el('details').open){event.preventDefault();el('search').focus();}});
async function copy(text,feedback){try{await navigator.clipboard.writeText(text);feedback.textContent=t('已复制');}catch{feedback.textContent=t('请手动复制：')+text;}}
function renderMediaSources(p){
 const route=window.UTM_MEDIA?.forPackage(p);
 if(!route)return '';
 return `<section class="installer-sources"><h3>${t('获取安装镜像')}</h3>${route.notice?`<p>${esc(route.notice)}</p>`:''}<div class="installer-source-links">${route.sources.map(source=>`<a href="${esc(source.url)}" target="_blank" rel="noopener noreferrer">${esc(source.title)} ↗</a>`).join('')}<a href="${esc(route.page)}">${t('更多镜像来源')}</a>${route.domesticPage?`<a href="${esc(route.domesticPage)}">${t('国产 Linux 官方入口')}</a>`:''}</div></section>`;
}
function renderDetails(p){
 const completeLinux=p.id==='linux-generic-apple-aarch64'&&p.delivery==='utm-bundle';
 const comparisonNote=completeLinux?'本轮已核验完整包导入；保留经核验的原 ASIF 空盘和 EFI 文件，不附安装介质。未重新运行安装器。':'本轮未重复启动测试；原系统盘、安装介质及变量状态未复制。';
 const comparisonReport=completeLinux?'docs/linux-apple-validation.json':p.architecture==='m68k'?'docs/m68k-audit.json':'docs/macd-comparison.html';
 const evidence=p.referenceComparison?`<section class="reference-evidence"><h3>${t('验证依据')}</h3><p>${esc(format('与本机已可用的 {reference} 实例配置对照一致。',{reference:t(p.referenceComparison.reference)}))}</p><p>${esc(format('覆盖范围：{coverage}。',{coverage:(p.validation?.coverage||[]).map(t).join(window.UTM_I18N.language==='en'?'; ':'；')}))} ${esc(t(comparisonNote))}</p><a href="${comparisonReport}">${t('查看对照记录')}</a></section>`:'';
 el('detail-content').innerHTML=`<h2 class="dialog-title" id="detail-title">${esc(t(p.name))}</h2><p class="dialog-description">${esc(t(p.description))}</p><p class="package-status ${esc(p.status)}">${esc(t(p.statusText))}</p><dl class="detail-grid"><div><dt>${t('架构 / 后端')}</dt><dd>${esc(archName(p.architecture))} / ${esc(p.backend)}</dd></div><div><dt>${t('推荐内存 / CPU')}</dt><dd>${p.memoryMiB} MiB / ${cores(p.cores)}</dd></div><div><dt>${t(p.delivery==='local-creation'?'本机新建目标盘':'空白目标盘')}</dt><dd>${p.diskBytes/1073741824} GiB</dd></div><div><dt>${t('配置格式 / 核验基准')}</dt><dd>UTM v${p.configurationVersion||(p.family==='macOS'?2:4)} / 5.0.9</dd></div></dl>${renderRequirements(p)}<p class="detail-note">${esc(t(p.note))}</p>${renderMediaSources(p)}${evidence}${p.delivery==='local-creation'?`<section class="creation-evidence"><h3>${t('本机创建预设')}</h3><p>${t('此 ZIP 不含 .utm 实例、磁盘或安装镜像。解压后运行 Create.command，选择自己的安装介质，由 UTM 新建实例与独立平台状态。')}</p><p>${t('仅完成硬件预设对照和脚本检查，创建流程与安装器尚未实测。')}</p><a href="docs/apple-presets.json">${t('查看 Apple 预设对照记录')}</a></section>`:''}<p class="detail-source"><a href="docs/index.html?backend=${p.backend==='Apple Virtualization'?'apple':'qemu'}#resources">${t('配置调整教程')}</a></p><p class="detail-source">${t('来源：')}<a href="${esc(p.sourceUrl)}" target="_blank" rel="noopener noreferrer">${esc(t(p.source))}</a>${p.license?` · ${esc(p.license)}`:''}</p>${p.sha256?`<p class="hash-label">${t('下载包 SHA-256')}</p><p class="hash-value">${esc(p.sha256)}</p>`:''}<div class="dialog-actions">${p.download?`${downloadLink(p,false)}<button class="secondary-button" id="copy-hash" type="button">${t('复制校验值')}</button>`:`<span class="download-disabled">${t('修复完成前暂停下载')}</span>`}<span id="copy-feedback" class="dialog-feedback" role="status"></span></div>`;
 if(p.sha256&&el('copy-hash'))el('copy-hash').addEventListener('click',()=>copy(p.sha256,el('copy-feedback')));
}
el('results').addEventListener('click',event=>{
 const button=event.target.closest('[data-detail]');if(!button)return;
 activeDetail=catalog.find(item=>item.id===button.dataset.detail);
 renderDetails(activeDetail);
 el('details').showModal();
});
el('close-details').addEventListener('click',()=>el('details').close());
el('details').addEventListener('click',event=>{if(event.target===el('details')){const box=event.target.getBoundingClientRect();if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)event.target.close();}});
el('copy-account').addEventListener('click',()=>copy('UTM老玩家',el('copy-account-status')));
document.addEventListener('utm:downloadsourcechange',()=>{render();if(el('details').open&&activeDetail)renderDetails(activeDetail);});
document.addEventListener('utm:languagechange',()=>{render();if(el('details').open&&activeDetail)renderDetails(activeDetail);el('copy-account-status').textContent='';});
render();
})();
