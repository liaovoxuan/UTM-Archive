'use strict';
(() => {
const catalog=window.UTM_CATALOG?.items||[];
const el=id=>document.getElementById(id);
const esc=text=>String(text??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const archName=value=>({aarch64:'ARM64',x86_64:'x86_64',i386:'x86 · 32 位',ppc:'PowerPC'}[value]||value);
const symbols={Windows:'⊞',Linux:'>_',macOS:'◫',BSD:'⌁'};
const compact=bytes=>bytes<1024?`${bytes} B`:bytes<1048576?`${(bytes/1024).toFixed(1)} KB`:`${(bytes/1048576).toFixed(1)} MB`;
let family='all';
const counts=catalog.reduce((out,p)=>{out[p.family]=(out[p.family]||0)+1;return out;},{all:catalog.length});
document.querySelectorAll('[data-count]').forEach(node=>node.textContent=counts[node.dataset.count]||0);
el('total-count').textContent=catalog.length;
function render(){
 const query=el('search').value.trim().toLowerCase(),architecture=el('architecture').value,status=el('status').value;
 const items=catalog.filter(p=>(family==='all'||p.family===family)&&(architecture==='all'||p.architecture===architecture)&&(status==='all'||p.status===status)&&(!query||`${p.name} ${p.id} ${p.family} ${p.architecture} ${archName(p.architecture)} ${(p.aliases||[]).join(' ')}`.toLowerCase().includes(query)));
 el('result-count').textContent=`显示 ${items.length} 个配置${family==='all'?'':` · ${family==='macOS'?'经典 Mac':family}`}`;
 el('empty').hidden=items.length!==0;
 el('results').innerHTML=items.map(p=>`<article class="package-card"><div class="package-heading"><div class="os-icon ${esc(p.family)}" aria-hidden="true">${symbols[p.family]||'▤'}</div><div><h3>${esc(p.name)}</h3><p class="package-subtitle">${esc(archName(p.architecture))} / ${esc(p.backend)}</p></div></div><p class="package-description">${esc(p.description)}</p><div class="package-specs"><span>${p.memoryMiB>=1024?`${p.memoryMiB/1024} GB`:`${p.memoryMiB} MB`} 内存</span><span>${p.cores} 核</span><span>${p.diskBytes/1073741824} GiB 空盘</span></div><p class="package-status ${esc(p.status)}">${esc(p.statusText)}</p><div class="package-actions"><button type="button" class="detail-button" data-detail="${esc(p.id)}" aria-label="查看 ${esc(p.name)} ${esc(archName(p.architecture))} 详情">查看详情</button>${p.download?`<a class="download-button" href="${esc(p.download)}" download aria-label="下载 ${esc(p.name)} ${esc(archName(p.architecture))} 配置">下载配置 · ${compact(p.bytes)}</a>`:'<span class="download-disabled">暂停下载</span>'}</div></article>`).join('');
}
document.querySelectorAll('.family').forEach(button=>button.addEventListener('click',()=>{family=button.dataset.family;document.querySelectorAll('.family').forEach(node=>{node.classList.toggle('active',node===button);node.setAttribute('aria-pressed',node===button?'true':'false');});render();}));
el('filters').addEventListener('submit',e=>e.preventDefault());
['search','architecture','status'].forEach(id=>el(id).addEventListener(id==='search'?'input':'change',render));
el('reset').addEventListener('click',()=>{el('filters').reset();document.querySelector('[data-family="all"]').click();el('search').focus();});
document.addEventListener('keydown',event=>{if(event.key==='/'&&!['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName)&&!el('details').open){event.preventDefault();el('search').focus();}});
async function copy(text,feedback){try{await navigator.clipboard.writeText(text);feedback.textContent='已复制';}catch{feedback.textContent=`请手动复制：${text}`;}}
el('results').addEventListener('click',event=>{
 const button=event.target.closest('[data-detail]');if(!button)return;
 const p=catalog.find(item=>item.id===button.dataset.detail);
 const evidence=p.referenceComparison?`<section class="reference-evidence"><h3>验证依据</h3><p>与本机已可用的 ${esc(p.referenceComparison.reference)} 实例配置对照一致。</p><p>覆盖范围：${esc((p.validation?.coverage||[]).join('；'))}。本轮未重复启动测试；原系统盘、安装介质及变量状态未复制。</p><a href="docs/macd-comparison.html">查看对照记录</a></section>`:'';
 el('detail-content').innerHTML=`<h2 class="dialog-title" id="detail-title">${esc(p.name)}</h2><p class="dialog-description">${esc(p.description)}</p><p class="package-status ${esc(p.status)}">${esc(p.statusText)}</p><dl class="detail-grid"><div><dt>架构 / 后端</dt><dd>${esc(archName(p.architecture))} / ${esc(p.backend)}</dd></div><div><dt>推荐内存 / CPU</dt><dd>${p.memoryMiB} MiB / ${p.cores} 核</dd></div><div><dt>空白目标盘</dt><dd>${p.diskBytes/1073741824} GiB</dd></div><div><dt>配置格式 / 核验基准</dt><dd>UTM v${p.configurationVersion||(p.family==='macOS'?2:4)} / 5.0.9</dd></div></dl><p class="detail-note">${esc(p.note)}</p>${evidence}<p class="detail-source">来源：<a href="${esc(p.sourceUrl)}" target="_blank" rel="noopener noreferrer">${esc(p.source)}</a>${p.license?` · ${esc(p.license)}`:''}</p>${p.sha256?`<p class="hash-label">下载包 SHA-256</p><p class="hash-value">${esc(p.sha256)}</p>`:''}<div class="dialog-actions">${p.download?`<a class="download-button" href="${esc(p.download)}" download>下载配置 · ${compact(p.bytes)}</a><button class="secondary-button" id="copy-hash" type="button">复制校验值</button>`:'<span class="download-disabled">修复完成前暂停下载</span>'}<span id="copy-feedback" class="dialog-feedback" role="status"></span></div>`;
 if(p.sha256)el('copy-hash').addEventListener('click',()=>copy(p.sha256,el('copy-feedback')));
 el('details').showModal();
});
el('close-details').addEventListener('click',()=>el('details').close());
el('details').addEventListener('click',event=>{if(event.target===el('details')){const box=event.target.getBoundingClientRect();if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)event.target.close();}});
el('copy-account').addEventListener('click',()=>copy('UTM老玩家',el('copy-account-status')));
render();
})();
