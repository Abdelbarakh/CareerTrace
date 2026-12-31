'use strict';
(function(){
const categories=['tech','other','unknown'],statuses=['open','rejected','offer','withdrawn','unknown'];
const attendedStatuses=new Set(['attended','completed']);
function validDate(value){return typeof value==='string' && /^\d{4}-\d{2}-\d{2}(?:$|T)/.test(value)&&Number.isFinite(Date.parse(value))?value.slice(0,10):null;}
function caseDate(c){return validDate(c.applied_date)||validDate(c.first_evidence_date);}
function normalize(raw){
 if(!raw||typeof raw!=='object')return null;
 return {id:String(raw.id??''),company:String(raw.company??''),role:String(raw.role??''),category:categories.includes(raw.category)?raw.category:'unknown',status:statuses.includes(raw.status)?raw.status:'unknown',applied_date:validDate(raw.applied_date),first_evidence_date:validDate(raw.first_evidence_date),request:raw.request===true,interviews:Array.isArray(raw.interviews)?raw.interviews.filter(x=>x&&typeof x==='object').map(x=>({date:validDate(x.date),status:String(x.status??'').toLowerCase()})):[],outcome_date:validDate(raw.outcome_date)};
}
function filterCases(cases,year,category){return cases.filter(c=>(year==='all'||caseDate(c)?.startsWith(year+'-'))&&(category==='all'||c.category===category));}
function compute(cases){
 const result={total:cases.length,responses:0,invited:0,attendedCases:0,invitations:0,attended:0,offers:0,requests:0,status:Object.fromEntries(statuses.map(s=>[s,0])),category:Object.fromEntries(categories.map(s=>[s,{total:0,offers:0}])),months:Array(12).fill(0)};
 for(const c of cases){
  const n=c.interviews.length,a=c.interviews.filter(i=>attendedStatuses.has(i.status)).length;
  result.responses+=Number(c.request||n>0||['offer','rejected'].includes(c.status));
  result.requests+=Number(c.request);result.invited+=Number(n>0);result.attendedCases+=Number(a>0);result.invitations+=n;result.attended+=a;
  result.offers+=Number(c.status==='offer');result.status[c.status]++;result.category[c.category].total++;result.category[c.category].offers+=Number(c.status==='offer');
  const date=caseDate(c);if(date){const month=Number(date.slice(5,7));if(month>=1&&month<=12)result.months[month-1]++;}
 }
 return result;
}
const demoCompanies=['Fictional Blueplain Labs','Fictional Amber Orbit','Fictional Linden Harbor','Fictional Northglass Works','Fictional Paper Comet','Fictional Quiet Peak','Fictional Flintway Studio','Fictional Violet Current','Fictional Mosslight Systems','Fictional Cedar Arc','Fictional Parcel Cloud','Fictional Twin Lantern'];
const demoRoles=['Data Analyst','IT Support','Software Engineer','Quality Analyst','Product Analyst','Operations Coordinator','Platform Engineer','Technical Assistant'];
const demoCases=Array.from({length:36},(_,i)=>{
 const monthSlots=[0,1,1,2,2,3,3,3,3,4,4,4,5,5,5,5,5,6,6,6,6,7,7,8,8,8,8,8,9,9,9,10,10,10,10,11];
 const yr=2025+Number(i%3===0),month=String(1+monthSlots[i]).padStart(2,'0'), day=String(1+(i*3)%24).padStart(2,'0');
 return normalize({id:'synthetic-'+(i+1),company:demoCompanies[i%12],role:demoRoles[i%8],category:i%5===0?'other':i%11===0?'unknown':'tech',status:i%9===0?'offer':i%4===0?'rejected':i%17===0?'withdrawn':'open',applied_date:yr+'-'+month+'-'+day,request:i%3===0,interviews:i%4===0?[{date:yr+'-'+month+'-26',status:i%8===0?'attended':'scheduled'}]:[],outcome_date:null});
});
function parseMobileSnapshot(data){if(!data||data.mode!=='local'||!Array.isArray(data.cases)||data.cases.length>10000)return null;return {connected:false,accounts_count:0,last_sync:null,cases:data.cases.map(normalize).filter(Boolean)};}
if(typeof module!=='undefined'&&module.exports)module.exports={compute,filterCases,normalize,caseDate,demoCases,parseMobileSnapshot};
if(typeof document==='undefined')return;
const $=id=>document.getElementById(id);
const androidMode=typeof window.CareerTraceAndroid?.importFile==='function';
const nativeGmail=androidMode&&typeof window.CareerTraceAndroid.connectGmail==='function';
const localHost=!androidMode&&['localhost','127.0.0.1','[::1]','::1'].includes(location.hostname);
const webGmail=!androidMode&&!localHost&&location.protocol==='https:';
function loadPref(key,fallback){try{return localStorage.getItem('careertrace-'+key)||fallback;}catch{return fallback;}}
function savePref(key,value){try{localStorage.setItem('careertrace-'+key,value);}catch{}}
let locale=loadPref('locale','en');if(!AL_LOCALES[locale])locale='en';
let theme=loadPref('theme',matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');if(!['dark','light'].includes(theme))theme='light';
let local={connected:false,cases:[],accounts_count:0,last_sync:null},demo=false,loading=localHost,localError=false,androidImported=false;
let gmailToken=null,gmailAbort=null,gmailConnecting=false,gmailMessage='',gmailCoverage=null,gmailProgress=null,gmailEpoch=0,gisLoading=null;
const t=key=>AL_LOCALES[locale][key]||AL_LOCALES.en[key]||key;
const num=n=>new Intl.NumberFormat(locale).format(n);
const pct=(n,total)=>total?new Intl.NumberFormat(locale,{style:'percent',maximumFractionDigits:0}).format(n/total):'—';
function dateFmt(date){if(!date)return '—';try{return new Intl.DateTimeFormat(locale,{dateStyle:'medium',timeZone:'UTC'}).format(new Date(date.length===10?date+'T12:00:00Z':date));}catch{return '—';}}
function el(tag,cls,content){const node=document.createElement(tag);if(cls)node.className=cls;if(content!==undefined)node.textContent=content;return node;}
function setText(id,value){$(id).textContent=value;}
function empty(container,symbol,ready,filtered){const box=el('div','empty');box.append(el('span','empty-symbol',symbol),el('strong','',t(ready?'noData':'notReady')),el('span','',t(ready?(filtered?'noFilter':'noData'):(androidMode?(nativeGmail?'nativeHint':'mobileHint'):(webGmail?'webConsent':'connectPrompt')))));container.append(box);}
function row(label,value,max,color){const box=el('div','progress-row'),track=el('div','progress-track'),fill=el('div','progress-fill');fill.style.width=(max?100*value/max:0)+'%';fill.style.background=color;track.append(fill);box.append(el('span','',label),track,el('strong','',num(value)));return box;}
function renderCharts(m,ready,filtered){
 const targets=['monthlyChart','outcomeChart','pipelineChart','categoryChart'].map($);targets.forEach(x=>x.replaceChildren());
 if(!ready||!m.total){targets.forEach((x,i)=>empty(x,['▥','◉','≡','▤'][i],ready,filtered));return;}
 const bars=el('div','bars');const max=Math.max(1,...m.months);
 m.months.forEach((count,i)=>{const month=new Intl.DateTimeFormat(locale,{month:'short',timeZone:'UTC'}).format(new Date(Date.UTC(2025,i,1)));const item=el('div','bar-item'),track=el('div','bar-track'),fill=el('div','bar-fill');item.title=month+': '+num(count);fill.style.height=(count/max*100)+'%';track.append(fill);item.append(el('div','bar-number',num(count)),track,el('span','bar-label',month));bars.append(item);});targets[0].append(bars);
 const colors=['var(--blue)','var(--orange)','var(--green)','var(--indigo)','var(--grey)'];let start=0;const segments=[];const legend=el('div','legend');
 statuses.forEach((s,i)=>{const value=m.status[s],end=start+value/m.total*100;if(value)segments.push(colors[i]+' '+start+'% '+end+'%');start=end;const item=el('div','legend-row'),dot=el('i');dot.style.background=colors[i];item.append(dot,el('span','',t(s)),el('strong','',num(value)));legend.append(item);});
 const layout=el('div','donut-layout'),donut=el('div','donut'),inner=el('div','donut-inner');donut.style.background='conic-gradient('+segments.join(',')+')';donut.setAttribute('aria-hidden','true');inner.append(el('strong','',num(m.total)),el('small','',t('applications')));donut.append(inner);layout.append(donut,legend);targets[1].append(layout);
 const funnel=el('div','progress-rows');[['applications',m.total,'var(--blue)'],['responses',m.responses,'var(--teal)'],['invitations',m.invited,'var(--indigo)'],['attended',m.attendedCases,'var(--indigo)'],['offers',m.offers,'var(--green)']].forEach(([key,value,color])=>funnel.append(row(t(key),value,m.total,color)));targets[2].append(funnel);
 const list=el('div','category-list');categories.forEach(cat=>{const {total,offers}=m.category[cat];const line=el('div','category-line'),track=el('div','progress-track'),fill=el('div','progress-fill'),of=el('div','category-offer');fill.style.width=100*total/m.total+'%';of.style.width=(total?100*offers/total:0)+'%';fill.append(of);track.append(fill);line.append(el('span','',t(cat)),track,el('strong','',num(total)+' / '+num(offers)));list.append(line);});const key=el('div','category-legend');[['applications','var(--teal)'],['offers','var(--green)']].forEach(([k,color])=>{const label=el('span'),dot=el('i');dot.style.background=color;label.append(dot,document.createTextNode(t(k)));key.append(label);});targets[3].append(list,key);
}
function ledger(cases,ready,filtered){
 const body=$('ledgerBody');body.replaceChildren();if(!ready||!cases.length){setText('caseCount',ready?num(0):'—');empty(body,'▤',ready,filtered);return;}
 setText('caseCount',num(cases.length)+' '+t('count'));const wrap=el('div','table-wrap'),table=el('table'),thead=el('thead'),tr=el('tr'),tb=el('tbody');['company','role','date','category','invitations','attended','status'].forEach(key=>{const th=el('th','',t(key));th.scope='col';tr.append(th);});thead.append(tr);
 [...cases].sort((a,b)=>(caseDate(b)||'').localeCompare(caseDate(a)||'')).forEach(c=>{const r=el('tr');[c.company||'—',c.role||'—',dateFmt(caseDate(c)),t(c.category),num(c.interviews.length),num(c.interviews.filter(i=>attendedStatuses.has(i.status)).length)].forEach(val=>r.append(el('td','',val)));const status=el('td');status.append(el('span','status-pill',t(c.status)));r.append(status);tb.append(r);});table.append(thead,tb);wrap.append(table);body.append(wrap);
}
function translate(){
 document.documentElement.lang=locale;document.documentElement.dir=locale==='ar'?'rtl':'ltr';
 document.querySelectorAll('[data-i18n]').forEach(node=>node.textContent=t(node.dataset.i18n));document.querySelectorAll('[data-i18n-aria]').forEach(node=>node.setAttribute('aria-label',t(node.dataset.i18nAria)));
 $('language').value=locale;document.title='CareerTrace | '+t('overview');setText('themeText',t(theme==='dark'?'light':'dark'));
}
function render(){
 translate();
 const localReady=local.connected||local.cases.length>0||androidImported,ready=demo||localReady,source=demo?demoCases:local.cases;
 const previousYear=$('year').value||'all';const years=[...new Set(source.map(c=>caseDate(c)?.slice(0,4)).filter(Boolean))].sort().reverse();
 const all=el('option','',t('allYears'));all.value='all';$('year').replaceChildren(all,...years.map(y=>{const o=el('option','',new Intl.NumberFormat(locale,{useGrouping:false}).format(Number(y)));o.value=y;return o;}));$('year').value=years.includes(previousYear)?previousYear:'all';
 const category=$('category').value,filtered=$('year').value!=='all'||category!=='all';const cases=ready?filterCases(source,$('year').value,category):[];const m=compute(cases);
 $('mode').className='mode '+(demo?'demo':localReady?'ready':'');setText('modeText',t(demo?'sampleMode':loading?'loading':localReady?'localData':'disconnected'));
 setText('connectionTitle',t(localReady?'localData':'connectTitle'));let desc=t(localReady?'localDescription':localError?'syncError':'connectDescription');if(local.connected){desc+=' '+t('accounts')+': '+num(local.accounts_count)+'. '+t('lastSync')+': '+dateFmt(local.last_sync)+'.';}setText('connectionDescription',desc);
 $('refresh').hidden=!localHost;$('refresh').disabled=loading;$('connect').hidden=androidMode?!nativeGmail:(!webGmail&&local.connected);$('androidImport').hidden=!androidMode;$('androidClear').hidden=!androidMode||!androidImported;$('navConnect').hidden=androidMode&&!nativeGmail;if(androidMode){setText('connectionTitle',t(androidImported?'localData':'importLedger'));setText('connectionDescription',t(nativeGmail?'nativeHint':'mobileHint'));}if(webGmail)setText('connectionDescription',t(local.connected?'webConnected':'webConsent'));if(webGmail||nativeGmail){$('connect').hidden=local.connected||gmailConnecting||loading;$('gmailSync').hidden=!local.connected;$('gmailSync').disabled=loading;$('gmailDisconnect').hidden=!local.connected&&!gmailConnecting&&!gmailToken&&!(webGmail&&local.cases.length);$('gmailCancel').hidden=!webGmail||!gmailAbort;setText('gmailStatusText',gmailProgress?t('scanning')+' '+num(gmailProgress.scanned||0)+(gmailProgress.listed?' / '+num(gmailProgress.listed):''):gmailMessage?t(gmailMessage):'');let cv=gmailCoverage;setText('gmailCoverage',cv?t('scannedMessages')+': '+num(cv.scanned||0)+' · '+t('matchedMessages')+': '+num(cv.matched||0)+' · '+t(cv.truncated||cv.complete===false?'partialScan':'scanComplete'):'');$('gmailStatusPanel').hidden=!(gmailProgress||gmailMessage||cv);}$('demoBanner').hidden=!demo;$('demo').setAttribute('aria-pressed',String(demo));setText('demo',t(demo?'leaveDemo':'tryDemo'));
 if(window.CareerTraceReact){
  setText('caseCount',ready?(cases.length?num(cases.length)+' '+t('count'):num(0)):'—');
  window.CareerTraceReact.render({m,cases,ready,filtered,locale,t,num,pct,dateFmt,caseDate,emptyHint:t(ready?(filtered?'noFilter':'noData'):(androidMode?(nativeGmail?'nativeHint':'mobileHint'):(webGmail?'webConsent':'connectPrompt')))});
  return;
 }
 setText('applicationsValue',ready?num(m.total):'—');setText('responsesValue',ready?num(m.responses):'—');setText('interviewsValue',ready?num(m.invitations):'—');setText('offersValue',ready?num(m.offers):'—');setText('interviewHint',ready?t('invitations')+': '+num(m.invitations)+' · '+t('attended')+': '+num(m.attended):t('interviewsHint'));setText('offersHint',ready?t('offerRate')+' · '+pct(m.offers,m.total):t('offersHint'));
 renderCharts(m,ready,filtered);ledger(cases,ready,filtered);
 document.querySelectorAll('.kpi-spark').forEach(x=>x.remove());
 if(ready&&m.total){const series=[m.months,Array(12).fill(0),Array(12).fill(0),Array(12).fill(0)];
 for(const c of cases){const date=caseDate(c);if(!date)continue;const n=Number(date.slice(5,7))-1;series[1][n]+=Number(c.request||c.interviews.length>0||['offer','rejected'].includes(c.status));series[2][n]+=c.interviews.length;series[3][n]+=Number(c.status==='offer');}
 document.querySelectorAll('.kpi').forEach((card,i)=>{const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),line=document.createElementNS(ns,'polyline');svg.setAttribute('class','kpi-spark');svg.setAttribute('viewBox','0 0 110 38');svg.setAttribute('aria-hidden','true');const max=Math.max(1,...series[i]);line.setAttribute('points',series[i].map((v,j)=>j*10+','+(35-30*v/max)).join(' '));line.setAttribute('fill','none');line.setAttribute('stroke','currentColor');line.setAttribute('stroke-width','2.2');line.setAttribute('stroke-linejoin','round');svg.append(line);card.append(svg);});}
}
async function refresh(){
 if(!localHost)return;
 loading=true;localError=false;render();
 try{const res=await fetch('/api/dashboard',{cache:'no-store',credentials:'same-origin',headers:{Accept:'application/json'},signal:AbortSignal.timeout(6000)});if(!res.ok)throw Error('not available');const data=await res.json();if(data.mode!=='local'||typeof data.connected!=='boolean'||!Array.isArray(data.cases))throw Error('invalid response');local={connected:data.connected,accounts_count:Number.isFinite(data.accounts_count)?data.accounts_count:0,last_sync:typeof data.last_sync==='string'?data.last_sync:null,cases:data.cases.map(normalize).filter(Boolean)};}catch{localError=true;}finally{loading=false;render();}
}
function applyTheme(){document.documentElement.dataset.theme=theme;$('theme').setAttribute('aria-pressed',String(theme==='dark'));}
$('language').addEventListener('change',()=>{locale=$('language').value;savePref('locale',locale);render();});
$('theme').addEventListener('click',()=>{theme=theme==='dark'?'light':'dark';savePref('theme',theme);applyTheme();render();});
$('year').addEventListener('change',render);$('category').addEventListener('change',render);$('demo').addEventListener('click',()=>{demo=!demo;$('year').value='all';$('category').value='all';render();});
$('refresh').addEventListener('click',refresh);$('androidImport').addEventListener('click',()=>window.CareerTraceAndroid.importFile());$('androidClear').addEventListener('click',()=>window.CareerTraceAndroid.clearFile());$('connect').addEventListener('click',openConnect);['closeDialog','doneDialog'].forEach(id=>$(id).addEventListener('click',()=>$('connectDialog').close()));$('navConnect').addEventListener('click',openConnect);$('connectDialog').addEventListener('close',()=>($('connect').hidden?$('navConnect'):$('connect')).focus());
if(androidMode)window.careerTraceImport=(data)=>{const imported=parseMobileSnapshot(data);if(!imported)return;local=imported;if(nativeGmail&&data.connected===true){local.connected=true;local.accounts_count=Number(data.accounts_count)||1;local.last_sync=typeof data.last_sync==='string'?data.last_sync:null;gmailCoverage=data.coverage||null;}androidImported=data.cleared!==true;gmailConnecting=false;loading=false;demo=false;$('year').value='all';$('category').value='all';render();};
if(nativeGmail)window.careerTraceGmailStatus=(data)=>{const state=data?.state||'error';gmailConnecting=state==='connecting';loading=state==='syncing';gmailMessage=({connecting:'authorizing',syncing:'scanning',connected:'webConnected',disconnected:'disconnected',error:'gmailFailure',needs_setup:'androidSetup',cancelled:'syncCancelled'})[state]||'gmailFailure';if(data?.message==='local_disconnected_revoke_failed')gmailMessage='revokeWarning';if(data?.message==='authorization_expired'){gmailMessage='reauthorize';local.connected=false;}if(state==='syncing'&&Number.isFinite(data?.count))gmailProgress={scanned:data.count,listed:0};else gmailProgress=null;if(state==='disconnected'){local={connected:false,cases:[],accounts_count:0,last_sync:null};androidImported=false;gmailCoverage=null;}render();};
function loadGis(){if(window.google?.accounts?.oauth2)return Promise.resolve();if(gisLoading)return gisLoading;gisLoading=new Promise((resolve,reject)=>{const script=document.createElement('script');script.src='https://accounts.google.com/gsi/client';script.async=true;script.onload=()=>window.google?.accounts?.oauth2?resolve():reject(new Error('GIS'));script.onerror=()=>{gisLoading=null;reject(new Error('GIS'));};document.head.append(script);});return gisLoading;}
async function openConnect(){if(nativeGmail){window.CareerTraceAndroid.connectGmail();return;}if(!webGmail){$('connectDialog').showModal();return;}$('gmailDialog').showModal();$('gmailDialogMessage').textContent=t('loading');$('gmailAuthorize').disabled=true;try{await loadGis();$('gmailDialogMessage').textContent='';$('gmailAuthorize').disabled=false;}catch{$('gmailDialogMessage').textContent=t('gmailFailure');}}
function clearGmail(revoke){gmailEpoch++;gmailAbort?.abort();gmailAbort=null;gmailConnecting=false;loading=false;gmailProgress=null;gmailCoverage=null;const old=gmailToken;gmailToken=null;local={connected:false,cases:[],accounts_count:0,last_sync:null};androidImported=false;demo=false;gmailMessage='disconnected';if(revoke&&old&&window.google?.accounts?.oauth2){try{const epoch=gmailEpoch;window.google.accounts.oauth2.revoke(old.access_token,(r)=>{if(epoch===gmailEpoch&&(r?.successful===false||r?.error)){gmailMessage='revokeWarning';render();}});}catch{}}render();}
async function syncOnline(){if(!gmailToken||gmailAbort)return;const epoch=gmailEpoch;const controller=new AbortController();gmailAbort=controller;gmailProgress={scanned:0,listed:0};gmailMessage='scanning';loading=true;demo=false;render();try{const data=await window.CareerTraceGmail.sync(gmailToken,{since:$('gmailSince').value,maxMessages:Number($('gmailLimit').value),signal:controller.signal,onProgress:p=>{if(epoch!==gmailEpoch)return;gmailProgress=p;render();}});if(epoch!==gmailEpoch)return;local={connected:true,cases:data.cases.map(normalize).filter(Boolean),accounts_count:1,last_sync:data.last_sync||null};gmailCoverage=data.coverage||null;gmailMessage='syncDone';$('year').value='all';$('category').value='all';}catch(e){if(epoch!==gmailEpoch)return;gmailMessage=e?.code==='AUTH'?'reauthorize':e?.code==='ABORT'||controller.signal.aborted?'syncCancelled':e?.code==='RATE_LIMIT'?'rateLimited':'gmailFailure';if(e?.code==='AUTH'){gmailToken=null;local.connected=false;}}finally{if(epoch===gmailEpoch){gmailAbort=null;gmailProgress=null;loading=false;render();}}}
$('gmailForm').addEventListener('submit',e=>{e.preventDefault();if(!webGmail||!window.google?.accounts?.oauth2||gmailConnecting)return;const id=$('gmailClient').value.trim();if(!/^[a-zA-Z0-9_-]+\.apps\.googleusercontent\.com$/.test(id)){$('gmailDialogMessage').textContent=t('invalidClient');return;}const scope='https://www.googleapis.com/auth/gmail.readonly';const epoch=++gmailEpoch;gmailConnecting=true;gmailMessage='authorizing';$('gmailAuthorize').disabled=true;render();const error=()=>{if(epoch!==gmailEpoch)return;gmailConnecting=false;gmailMessage='gmailFailure';$('gmailAuthorize').disabled=false;$('gmailDialogMessage').textContent=t('gmailFailure');render();};try{const client=window.google.accounts.oauth2.initTokenClient({client_id:id,scope,include_granted_scopes:false,callback:(response)=>{if(epoch!==gmailEpoch)return;if(!response?.access_token||response.error||!window.google.accounts.oauth2.hasGrantedAllScopes(response,scope)){error();return;}gmailToken={access_token:response.access_token,scope:response.scope};gmailConnecting=false;$('gmailAuthorize').disabled=false;$('gmailDialog').close();syncOnline();},error_callback:error});client.requestAccessToken({prompt:'consent'});}catch{error();}});
$('closeGmailDialog').addEventListener('click',()=>{$('gmailDialog').close();});$('gmailSync').addEventListener('click',()=>nativeGmail?window.CareerTraceAndroid.syncGmail():syncOnline());$('gmailDisconnect').addEventListener('click',()=>nativeGmail?window.CareerTraceAndroid.disconnectGmail():clearGmail(true));$('gmailCancel').addEventListener('click',()=>gmailAbort?.abort());
document.querySelectorAll('.side-nav a').forEach(link=>link.addEventListener('click',()=>{document.querySelectorAll('.side-nav a').forEach(a=>{a.classList.toggle('nav-active',a===link);if(a===link)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});}));
applyTheme();render();if(localHost)refresh();
})();
