'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const {SCOPE,sync}=require('../docs/gmail-sync.js');
const token={access_token:'synthetic-token',scope:SCOPE};
const message=(id,subject,snippet,opts={})=>({id,threadId:'thread-a',internalDate:'1700000000000',
  payload:{headers:[{name:'Subject',value:subject},{name:'From',value:'Example GmbH <recruiting@example.test>'}]},snippet,...opts});
function fixture(pages,items,opts={}){
  const calls=[];
  const fetchImpl=async(url,request)=>{
    assert.equal(request.method,'GET');
    assert.equal(request.headers.Authorization,'Bearer synthetic-token');
    assert.equal(request.credentials,'omit');
    assert.equal(request.redirect,'error');
    const u=new URL(url);assert.equal(u.origin,'https://gmail.googleapis.com');
    calls.push(u);
    if(u.pathname.endsWith('/profile'))return Response.json({emailAddress:'private@example.test'});
    if(u.pathname.endsWith('/messages')){
      const page=u.searchParams.get('pageToken')||'first';
      assert.match(u.searchParams.get('q'),/-in:drafts/);
      return Response.json(pages[page]);
    }
    const id=u.pathname.split('/').at(-1);
    assert.deepEqual(u.searchParams.get('fields'),'id,threadId,labelIds,internalDate,snippet,payload(headers)');
    if(opts.fail?.[id])return opts.fail[id]();
    return Response.json(items[id]);
  };
  return {fetchImpl,calls};
}
test('pagination, deduplication and conservative case classification',async()=>{
  const items={
    m1:message('m1','Bewerbung als Data Engineer - JR10001','Vielen Dank für Ihre Bewerbung.'),
    m2:message('m2','Einladung zum Vorstellungsgespräch JR10001','15.01.2027 um 11:00'),
    m3:message('m3','Einladung zum Vorstellungsgespräch JR10001','15.01.2027 um 11:00'),
    m4:message('m4','Fachliche Zusage JR10001','We are pleased to offer you the role. SECRET_SNIPPET'),
    m5:message('m5','Job alert internship','Job recommendations'),
    m6:message('m6','Application for Developer: REF1234','Please provide additional documents.',{threadId:'thread-b'}),
    m7:message('m7','Absage REF1234','Other message',{threadId:'thread-b'}),
    m8:message('m8','Fachliche Zusage REF1234','Other message',{threadId:'thread-b'}),
    m9:message('m9','Verification code: application','SECRET authentication code')
  };
  const pageA=['m1','m2','m3','m4','m5'].map(id=>({id}));
  const pageB=['m3','m6','m7','m8','m9'].map(id=>({id}));
  const f=fixture({first:{messages:pageA,nextPageToken:'next'},next:{messages:pageB}},items);
  const progress=[];
  const result=await sync(token,{fetchImpl:f.fetchImpl,onProgress:p=>progress.push(p)});
  assert.equal(result.coverage.listed,9);
  assert.equal(result.coverage.scanned,9);
  assert.equal(result.coverage.matched,7);
  assert.equal(result.coverage.complete,true);
  assert.equal(result.coverage.evidence,'subject+snippet');
  assert.equal(result.cases.length,2);
  const offer=result.cases.find(c=>c.status==='offer');
  assert.equal(offer.role,'Data Engineer');
  assert.equal(offer.company,'Example GmbH');
  assert.deepEqual(offer.interviews,[{date:'2027-01-15T11:00:00',status:'invited'}]);
  assert.equal(offer.applied_date,null);
  assert.equal(offer.category,'unknown');
  const conflict=result.cases.find(c=>c.status==='unknown');
  assert.equal(conflict.request,true);
  assert.equal(conflict.outcome_date,null);
  assert.equal(progress.at(-1).phase,'done');
  assert.doesNotMatch(JSON.stringify(result),/SECRET|private@example.test|synthetic-token/);
  const again=await sync(token,{fetchImpl:f.fetchImpl});
  assert.deepEqual(again.cases,result.cases);
});
test('limit and 404 are explicit partial coverage',async()=>{
  const f=fixture({first:{messages:[{id:'m1'}],nextPageToken:'remaining'}},{},{fail:{m1:()=>new Response('',{status:404})}});
  const r=await sync(token,{fetchImpl:f.fetchImpl,maxMessages:1});
  assert.equal(r.coverage.complete,false);
  assert.equal(r.coverage.truncated,true);
  assert.equal(r.coverage.skipped,1);
  assert.equal(r.cases.length,0);
});
test('scope, expiry, access, and rate limit failures expose safe codes',async()=>{
  await assert.rejects(sync({access_token:'fake',scope:'mail.modify'},{fetchImpl:()=>{throw Error('must not fetch');}}),{code:'ACCESS'});
  for(const [status,code] of [[401,'AUTH'],[403,'ACCESS'],[429,'RATE_LIMIT']]){
    await assert.rejects(sync(token,{fetchImpl:async()=>new Response('{}',{status,headers:{'Retry-After':'60'}})}),{code});
  }
});
test('abort before network, and during scan',async()=>{
  const c=new AbortController();c.abort();
  await assert.rejects(sync(token,{signal:c.signal,fetchImpl:()=>{throw Error('must not fetch');}}),{code:'ABORT'});
  const c2=new AbortController();
  const f=fixture({first:{messages:[{id:'m1'}]}},{m1:message('m1','Application received','thank you for applying')});
  await assert.rejects(sync(token,{signal:c2.signal,fetchImpl:f.fetchImpl,onProgress:p=>{if(p.phase==='listing')c2.abort();}}),{code:'ABORT'});
});
test('bounded concurrency and retry',async()=>{
  let active=0,peak=0,retries=0;
  const refs=Array.from({length:10},(_,i)=>({id:'m'+i}));
  const fetchImpl=async(url)=>{
    if(url.includes('/profile?'))return Response.json({emailAddress:'private@example.test'});
    if(url.includes('/messages?'))return Response.json({messages:refs});
    const id=new URL(url).pathname.split('/').at(-1);
    if(id==='m0'&&retries++===0)return new Response('{}',{status:429});
    active++;peak=Math.max(peak,active);
    await new Promise(r=>setTimeout(r,5));
    active--;
    return Response.json(message(id,'Application received','thank you for applying',{threadId:id}));
  };
  const r=await sync(token,{fetchImpl});
  assert.equal(r.cases.length,10);
  assert(peak<=4);
  assert.equal(retries,2);
});
