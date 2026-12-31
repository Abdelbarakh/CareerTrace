/* CareerTrace Gmail scan. Read-only, memory-only, direct browser-to-Google.
 * Search matches and classifications are suggestions, not verified applications.
 * No message body or attachment is requested, and snippets are discarded.
 */
(function(root,factory){
  const api=factory();
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  if(root)root.CareerTraceGmail=api;
})(typeof window!=='undefined'?window:null,function(){
  'use strict';
  const SCOPE='https://www.googleapis.com/auth/gmail.readonly';
  const BASE='https://gmail.googleapis.com/gmail/v1/users/me/';
  const QUERY='{Bewerbung Bewerbungsunterlagen Praktikum Werkstudent Masterarbeit Abschlussarbeit Interview Vorstellungsgespräch Bewerbungsgespräch Notenspiegel Zusage Absage application internship thesis assessment jobangebot candidature entretien recrutement "job offer" "thank you for applying" "offer of employment"}';
  const RULES=[
    ['rejected',/\babsage\b|nicht (?:weiter )?berücksichtigen|nicht in die engere|leider.{0,80}(?:absagen|nicht weiter)|uns für andere (?:kandidat|bewerb)|not (?:to |be able to )?(?:move forward|proceed|shortlist)|decided to (?:pursue|move forward with) other candidates|regret to inform you.{0,120}(?:unsuccessful|not selected|not proceed)|ne (?:pourrons|pouvons) pas donner suite|candidature n.a pas été retenue/i],
    ['offer',/fachliche zusage|wir freuen uns.{0,80}(?:ihnen|dir).{0,80}(?:stelle|position) anzubieten|wir möchten (?:ihnen|dir).{0,80}(?:stelle|position) anbieten|(?:pleased|delighted|excited) to offer you|offer you the (?:position|role)|(?:formal )?offer of employment|heureux de vous proposer (?:le poste|un poste)/i],
    ['interview',/einladung zum (?:vorstellungs|bewerbungs)?gespräch|(?:einladen|einladung).{0,80}(?:vorstellungs|bewerbungs)gespräch|(?:vorstellungs|bewerbungs)gespräch.{0,60}(?:termin|einlad|stattfind|bestätig)|(?:invite|invitation).{0,65}(?:interview|assessment centre)|interview invitation|schedule (?:an|your) interview|interview (?:scheduled|confirmation)|invitation.{0,60}entretien/i],
    ['request',/fehlende unterlagen|bitte.{0,90}(?:nachreichen|notenspiegel|hochladen)|(?:senden|schicken|reichen) sie (?:uns )?.{0,60}(?:zeugnis|notenspiegel|unterlagen)|(?:please|kindly).{0,90}(?:provide|send|upload).{0,60}(?:documents|transcript|certificate)|request for additional documents|merci de.{0,60}(?:transmettre|fournir).{0,50}(?:documents|justificatifs)/i],
    ['open',/eingang.{0,30}bewerbung|bewerbung erhalten|thank you for applying|application (?:has been )?received|(?:have|we.ve) received your application|vielen dank für (?:ihre|deine) bewerbung|merci pour votre candidature|avons bien reçu votre candidature/i]
  ];
  const ALERT=/job alerts?|jobs für dich|stellenalarm|jobempfehlung|empfohlene stellen|recommended jobs|new jobs for you|jobs matching your|offres d.emploi pour vous/i;
  const CREDENTIAL=/verification code|security code|one.time (?:password|code)|login code|(?:password|passwort) (?:reset|zurücksetz|änder)|bestätigungscode|sicherheitscode|anmeldecode|code de vérification|code de connexion|\b(?:OTP|2FA|MFA)\b/i;
  const KEYWORDS=/bewerbung|praktikum|werkstudent|masterarbeit|abschlussarbeit|interview|vorstellungsgespräch|bewerbungsgespräch|notenspiegel|zusage|absage|application|internship|thesis|assessment|jobangebot|candidature|entretien|recrutement|job offer|thank you for applying|offer of employment/i;
  const REPLY=/^(?:re|aw|fwd|fw|wg|tr)\s*:/i;
  const JOB=/\b(?:JR_?\d{5,}|MER[0-9A-Z]{7}|REF\d{4,}[A-Z]?|A00\d{6,}|Job[- ]?ID[: #]+[\w-]+)\b/i;
  const ROLE=/\b(?:bewerbung\s+(?:als|für(?:\s+die\s+stelle\s+als)?)|application\s+for)\s+([^\r\n:;|<>]{3,100})/i;
  const ROLE_BLOCK=/@|https?:\/\/|www\.|password|passwort|kennwort|credential|secret|token|api[_ -]?key|\b\d{4,}\b|[=\[\]{}]/i;
  class SyncError extends Error{constructor(code,message){super(message);this.name='CareerTraceSyncError';this.code=code;}}
  const abort=()=>new SyncError('ABORT','Sync cancelled');
  const check=signal=>{if(signal?.aborted)throw abort();};
  function delay(ms,signal){
    check(signal);
    return new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>{signal?.removeEventListener('abort',cancel);resolve();},ms);
      function cancel(){clearTimeout(timer);signal?.removeEventListener('abort',cancel);reject(abort());}
      signal?.addEventListener('abort',cancel,{once:true});
    });
  }
  function clean(s){return String(s??'').replace(/&(?:amp|lt|gt|quot|apos|nbsp|#39);/g,m=>({'&amp;':'&','&lt;':'<','&gt;':'>','&quot;':'"','&apos;':"'",'&#39;':"'",'&nbsp;':' '})[m]).trim();}
  function header(msg,name){return clean(msg.payload?.headers?.find(h=>String(h.name).toLowerCase()===name)?.value);}
  function role(subject){
    const val=ROLE.exec(subject)?.[1]?.split(/\s+(?:bei|at|ref(?:erence)?|job[- ]?id)\b|\s+[-–—]\s+/i)[0].trim().replace(/^[ .,\-]+|[ .,\-]+$/g,'')||'';
    return val.length>=3&&val.length<=80&&!ROLE_BLOCK.test(val)&&/\p{L}/u.test(val)&&/^[\p{L}\p{N} ()/.,&+\-–_]+$/u.test(val)?val:null;
  }
  function company(from){
    const m=/^\s*(.*?)\s*<([^>]+)>\s*$/.exec(from);
    const label=(m?m[1].replace(/^"|"$/g,''):from.includes('@')?'':from).trim().replace(/\s+/g,' ');
    const domain=(m?m[2]:from).split('@')[1]?.trim().toLowerCase();
    if(label&&label.length<=150&&!ROLE_BLOCK.test(label)&&!/[<>]/.test(label))return label;
    // Do not infer a company from a consumer mailbox or personal address.
    if(domain&&/^[a-z0-9.-]+$/.test(domain)&&!/(?:^|\.)(?:gmail|outlook|hotmail|yahoo|icloud|gmx|web|protonmail)\./.test(domain))return domain;
    return 'Unknown';
  }
  function evidenceDate(stamp){
    if(!Number.isFinite(stamp)||stamp<=0)return null;
    const d=new Date(stamp);
    if(!Number.isFinite(d.getTime()))return null;
    const parts=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Berlin',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(d).map(p=>[p.type,p.value]));
    return parts.year+'-'+parts.month+'-'+parts.day;
  }
  function appointment(text){
    const dates=new Set();
    for(const m of text.matchAll(/\b(\d{1,2})\.(\d{1,2})\.(\d{4})[^\d]{0,30}(\d{1,2}):(\d{2})\b/g)){
      const [d,mo,y,h,mi]=m.slice(1).map(Number);
      const time=new Date(Date.UTC(y,mo-1,d,h,mi));
      if(time.getUTCFullYear()===y&&time.getUTCMonth()===mo-1&&time.getUTCDate()===d&&h<24&&mi<60)
        dates.add(`${String(y).padStart(4,'0')}-${String(mo).padStart(2,'0')}-${String(d).padStart(2,'0')}T${String(h).padStart(2,'0')}:${String(mi).padStart(2,'0')}:00`);
    }
    return dates.size===1?[...dates][0]:null;
  }
  function classify(text){
    const fresh=text.replace(/(?:if (?:you are|you.re) selected|if your application (?:is|has been) successful|should you be selected|falls (?:sie|du) (?:ausgewählt|in die engere)|wenn (?:sie|du) (?:ausgewählt|in die engere))[^.!?]*/gi,'');
    const hits=RULES.filter(([,p])=>p.test(fresh)).map(([label])=>label);
    return hits.includes('offer')&&hits.includes('rejected')?'conflict':hits[0]||'unknown';
  }
  function event(msg,account,ref){
    const subject=header(msg,'subject'),from=header(msg,'from');
    // Snippet is provider-selected and can contain quotes/truncated text.
    const snippet=clean(msg.snippet).split(/(?:\bOn .+ wrote:|\bAm .+ schrieb:|\bFrom: |\bVon: |Original Message|Forwarded message)/i)[0];
    const text=(subject+' '+snippet).replace(/\s+/g,' ');
    if(ALERT.test(subject)||CREDENTIAL.test(text)||!KEYWORDS.test(text))return null;
    const sent=msg.labelIds?.includes('SENT')||from.toLowerCase().includes('<'+account.toLowerCase()+'>')||from.toLowerCase()===account.toLowerCase();
    const status=sent||REPLY.test(subject)?'unknown':classify(text);
    return {mid:ref.id,thread:String(msg.threadId||ref.threadId||''),job:JOB.exec(text)?.[0].toUpperCase()||'',
      stamp:Number(msg.internalDate),status,company:sent?'Unknown':company(from),role:role(subject),
      appointment:status==='interview'?appointment(text):null};
  }
  async function stableId(account,key){
    const digest=await globalThis.crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify([account,key])));
    return Array.from(new Uint8Array(digest).slice(0,12),b=>b.toString(16).padStart(2,'0')).join('');
  }
  async function group(events,account){
    events.sort((a,b)=>(a.stamp||0)-(b.stamp||0)||a.mid.localeCompare(b.mid));
    const groups=new Map();
    // Mirror the tracker: job ID first, then Gmail thread, then message ID.
    for(const e of events){const key=e.job||e.thread||e.mid;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(e);}
    return Promise.all([...groups].map(async([key,history])=>{
      const terminal=history.filter(e=>['offer','rejected'].includes(e.status));
      const outcomes=new Set(terminal.map(e=>e.status));
      const conflict=history.some(e=>e.status==='conflict')||outcomes.size>1;
      const known=history.filter(e=>!['unknown','conflict'].includes(e.status));
      const status=conflict?'unknown':outcomes.size===1?terminal.at(-1).status:known.length?'open':'unknown';
      const roles=new Set(history.map(e=>e.role).filter(Boolean));
      const company=[...known].reverse().find(e=>e.company!=='Unknown')?.company||'Unknown';
      const seen=new Set(),interviews=[];
      for(const e of history.filter(e=>e.status==='interview')){
        if(e.appointment&&seen.has(e.appointment))continue;
        if(e.appointment)seen.add(e.appointment);
        interviews.push({date:e.appointment,status:'invited'});
      }
      return {id:await stableId(account,key),company,role:roles.size===1?[...roles][0]:'Unknown',category:'unknown',
        status,applied_date:null,first_evidence_date:history.map(e=>evidenceDate(e.stamp)).find(Boolean)||null,
        request:history.some(e=>e.status==='request'),interviews,
        outcome_date:!conflict&&outcomes.size===1?evidenceDate(terminal.at(-1).stamp):null};
    }));
  }
  function tokenValue(token){
    const value=typeof token==='string'?token:token?.access_token;
    if(typeof value!=='string'||!value.trim()||/\s/.test(value))throw new SyncError('AUTH','Connect Gmail first');
    if(typeof token==='object'&&token.scope!==undefined){
      const scopes=String(token.scope).trim().split(/\s+/);
      if(scopes.length!==1||scopes[0]!==SCOPE)throw new SyncError('ACCESS','Read-only Gmail permission required');
    }
    return value;
  }
  async function sync(token,{since='2023-01-01',maxMessages=1000,onProgress=()=>{},signal,fetchImpl=globalThis.fetch}={}){
    const access=tokenValue(token);
    const date=new Date(since+'T00:00:00Z');
    if(!/^\d{4}-\d{2}-\d{2}$/.test(since)||!Number.isFinite(date.getTime())||date.toISOString().slice(0,10)!==since)
      throw new SyncError('INPUT','Invalid start date');
    if(!Number.isInteger(maxMessages)||maxMessages<1||maxMessages>10000)throw new SyncError('INPUT','Message limit must be 1–10000');
    if(typeof fetchImpl!=='function')throw new SyncError('NETWORK','Network unavailable');
    let listed=0,scanned=0,matched=0,skipped=0,complete=true;
    const progress=phase=>{check(signal);onProgress({phase,listed,scanned,matched,maxMessages});};
    async function get(path,params={}){
      const url=BASE+path+'?'+new URLSearchParams(params);
      for(let attempt=0;;attempt++){
        check(signal);
        let response;
        try{response=await fetchImpl(url,{method:'GET',headers:{Authorization:'Bearer '+access,Accept:'application/json'},cache:'no-store',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal});}
        catch{check(signal);throw new SyncError('NETWORK','Gmail connection failed');}
        if(response.ok){try{return await response.json();}catch{throw new SyncError('PROTOCOL','Unexpected Gmail response');}}
        if(response.status===401)throw new SyncError('AUTH','Gmail authorization expired; reconnect');
        if(response.status===404)throw new SyncError('MISSING','Gmail message no longer available');
        let reason;
        if(response.status===403){try{reason=(await response.json()).error?.errors?.[0]?.reason;}catch{}}
        const retryable=response.status===429||response.status>=500||['rateLimitExceeded','userRateLimitExceeded','quotaExceeded'].includes(reason);
        if(retryable&&attempt<2){
          const retry=Number(response.headers?.get?.('Retry-After'));
          // Long quota waits require a later manual retry, not a busy loop.
          if(retry>10)throw new SyncError('RATE_LIMIT','Gmail rate limit; try again later');
          await delay(Math.max(250*2**attempt,retry>0?retry*1000:0),signal);continue;
        }
        if(retryable)throw new SyncError('RATE_LIMIT','Gmail temporarily limited requests; try again later');
        if(response.status===403)throw new SyncError('ACCESS','Gmail access denied; check consent and API configuration');
        throw new SyncError('PROTOCOL','Gmail request failed');
      }
    }
    progress('connecting');
    const profile=await get('profile',{fields:'emailAddress'});
    if(typeof profile.emailAddress!=='string'||!profile.emailAddress.includes('@'))throw new SyncError('PROTOCOL','Unexpected Gmail profile');
    const account=profile.emailAddress.toLowerCase();
    const refs=[],ids=new Set(),pageTokens=new Set();
    let pageToken;
    do{
      const data=await get('messages',{q:`after:${Math.floor(date.getTime()/1000)-1} -in:drafts ${QUERY}`,maxResults:String(Math.min(500,maxMessages-refs.length)),fields:'messages(id,threadId),nextPageToken',...(pageToken?{pageToken}:{})});
      if(!data||typeof data!=='object'||data.messages!==undefined&&!Array.isArray(data.messages))throw new SyncError('PROTOCOL','Unexpected Gmail message list');
      for(const ref of data.messages||[]){
        if(typeof ref.id!=='string'||!ref.id)throw new SyncError('PROTOCOL','Unexpected Gmail message ID');
        if(ids.has(ref.id))continue;
        if(refs.length===maxMessages){complete=false;break;}
        ids.add(ref.id);refs.push(ref);
      }
      listed=refs.length;progress('listing');
      pageToken=data.nextPageToken;
      if(pageToken&&refs.length>=maxMessages){complete=false;break;}
      if(pageToken&&pageTokens.has(pageToken))throw new SyncError('PROTOCOL','Gmail pagination repeated');
      if(pageToken)pageTokens.add(pageToken);
    }while(pageToken);
    const events=[];
    let next=0,failure=null;
    async function worker(){
      while(!failure){
        check(signal);
        const index=next++;
        if(index>=refs.length)return;
        const ref=refs[index];
        try{
          const msg=await get('messages/'+encodeURIComponent(ref.id),{format:'full',fields:'id,threadId,labelIds,internalDate,snippet,payload(headers)'});
          const e=event(msg,account,ref);
          if(e){events.push(e);matched++;}
          scanned++;
          progress('scanning');
        }catch(error){
          if(error.code==='MISSING'){skipped++;scanned++;progress('scanning');continue;}
          failure=error;return;
        }
      }
    }
    await Promise.all(Array.from({length:Math.min(4,refs.length)},worker));
    if(failure)throw failure;
    check(signal);
    const cases=await group(events,account);
    check(signal);progress('done');
    return {mode:'local',connected:true,cases,accounts_count:1,last_sync:new Date().toISOString(),
      coverage:{since,max_messages:maxMessages,listed,scanned,matched,skipped,complete:complete&&skipped===0,truncated:!complete,evidence:'subject+snippet'}};
  }
  return {SCOPE,sync};
});
