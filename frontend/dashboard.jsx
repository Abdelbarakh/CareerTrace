import React from 'react';
import { createRoot } from 'react-dom/client';
import { createPortal, flushSync } from 'react-dom';

// Presentation only: the existing controller remains the sole owner of OAuth,
// local/native acquisition, filtering and metric definitions. No token reaches React.
const colors = ['var(--blue)', 'var(--orange)', 'var(--green)', 'var(--indigo)', 'var(--grey)'];
const statuses = ['open', 'rejected', 'offer', 'withdrawn', 'unknown'];
const categories = ['tech', 'other', 'unknown'];
const attended = c => c.interviews.filter(i => ['attended', 'completed'].includes(i.status)).length;
function Empty({s, symbol}) {
  return <div className="empty"><span className="empty-symbol" aria-hidden="true">{symbol}</span><strong>{s.t(s.ready ? 'noData' : 'notReady')}</strong><span>{s.emptyHint}</span></div>;
}
function Spark({values}) {
  const max = Math.max(1, ...values);
  return <svg className="kpi-spark" viewBox="0 0 110 38" aria-hidden="true"><polyline points={values.map((v,i)=>`${i*10},${35-30*v/max}`).join(' ')} fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinejoin="round"/></svg>;
}
function MetricIcon({name}) {
  const paths={applications:<><rect x="5" y="4" width="14" height="16" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/></>,responses:<><path d="M9 10 5 14l4 4M5 14h10a4 4 0 0 0 0-8h-2"/></>,interviews:<><circle cx="12" cy="12" r="8"/><path d="M12 7v5l3 2"/></>,offers:<path d="m5 12 4 4L19 6"/>};
  return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>;
}
function Metrics({s}) {
  const {m,t,num,pct,ready,cases,caseDate} = s;
  const series = [m.months, Array(12).fill(0), Array(12).fill(0), Array(12).fill(0)];
  for (const c of cases) { const date = caseDate(c); if (!date) continue; const i=Number(date.slice(5,7))-1; if(i<0||i>11)continue;
    series[1][i]+=Number(c.request||c.interviews.length>0||['offer','rejected'].includes(c.status)); series[2][i]+=c.interviews.length; series[3][i]+=Number(c.status==='offer'); }
  const metrics = [
    ['applications','blue','▤',m.total,t('applicationsHint')],
    ['responses','teal','↩',m.responses,ready ? `${t('responseRate')} · ${pct(m.responses,m.total)}` : t('responsesHint')],
    ['interviews','indigo','◷',m.invitations,ready ? `${t('invitations')}: ${num(m.invitations)} · ${t('attended')}: ${num(m.attended)}` : t('interviewsHint'),'interviewHint'],
    ['offers','green','✓',m.offers,ready ? `${t('offerRate')} · ${pct(m.offers,m.total)}` : t('offersHint'),'offersHint']
  ];
  return metrics.map(([key,color,icon,value,hint,hintId],i)=><article className={`kpi kpi-${color}`} key={key}><div className="kpi-label"><span>{t(key)}</span><span className="kpi-icon" aria-hidden="true"><MetricIcon name={key}/></span></div><strong id={`${key}Value`}>{ready?num(value):'—'}</strong><small id={hintId}>{hint}</small>{ready&&m.total>0&&<Spark values={series[i]}/>}</article>);
}
function Monthly({s}) {
  if (!s.ready || !s.m.total) return <Empty s={s} symbol="▥"/>;
  const max=Math.max(1,...s.m.months), width=600, height=145;
  const rtl=s.locale==='ar';
  const points=s.m.months.map((v,i)=>[12+(rtl?11-i:i)*(width-24)/11, 12+(height-24)*(1-v/max)]);
  const line=points.map(([x,y],i)=>`${i?'L':'M'}${x},${y}`).join(' ');
  const area=`${line} L${points[11][0]},${height-7} L${points[0][0]},${height-7} Z`;
  return <div className="trend-chart" aria-label={s.t('monthly')}>
    <div className="trend-total"><strong>{s.num(s.m.months.reduce((a,b)=>a+b,0))}</strong><span>{s.t('applications')}</span></div>
    <svg className="trend-plot" viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="careertraceTrendFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="var(--area)" stopOpacity=".33"/><stop offset="100%" stopColor="var(--area)" stopOpacity=".025"/></linearGradient></defs>
      {[0,1,2,3,4].map(i=><line className="trend-grid" key={i} x1="0" x2={width} y1={12+i*(height-24)/4} y2={12+i*(height-24)/4}/>)}
      <path className="trend-fill" d={area}/><path className="trend-line" d={line}/>
      {points.map(([x,y],i)=><circle className="trend-point" key={i} cx={x} cy={y} r="3.1"/>)}
    </svg>
    <div className="bars trend-labels">{s.m.months.map((count,i)=>{const month=new Intl.DateTimeFormat(s.locale,{month:'short',timeZone:'UTC'}).format(new Date(Date.UTC(2025,i,1)));return <div className="bar-item" key={i} title={`${month}: ${s.num(count)}`}><div className="bar-number">{s.num(count)}</div><span className="bar-label">{month}</span></div>})}</div>
  </div>;
}
function Outcomes({s}) {
  if(!s.ready||!s.m.total)return <Empty s={s} symbol="◉"/>;
  let start=0; const segments=[];
  statuses.forEach((status,i)=>{const value=s.m.status[status],end=start+value/s.m.total*100;if(value)segments.push(`${colors[i]} ${start}% ${end}%`);start=end;});
  return <div className="donut-layout"><div className="donut" style={{background:`conic-gradient(${segments.join(',')})`}} aria-hidden="true"><div className="donut-inner"><strong>{s.num(s.m.total)}</strong><small>{s.t('applications')}</small></div></div><div className="legend">{statuses.map((status,i)=><div className="legend-row" key={status}><i style={{background:colors[i]}} aria-hidden="true"/><span>{s.t(status)}</span><strong>{s.num(s.m.status[status])}</strong></div>)}</div></div>;
}
function Pipeline({s}) {
  if(!s.ready||!s.m.total)return <Empty s={s} symbol="≡"/>;
  const stages=[['applications',s.m.total,'var(--blue)'],['responses',s.m.responses,'var(--teal)'],['invitations',s.m.invited,'var(--indigo)'],['attended',s.m.attendedCases,'var(--indigo)'],['offers',s.m.offers,'var(--green)']];
  return <div className="progress-rows">{stages.map(([key,value,color])=><div className="progress-row" key={key}><span>{s.t(key)}</span><div className="progress-track"><div className="progress-fill" style={{width:`${value/s.m.total*100}%`,background:color}}/></div><strong>{s.num(value)}</strong></div>)}</div>;
}
function Categories({s}) {
  if(!s.ready||!s.m.total)return <Empty s={s} symbol="▤"/>;
  return <><div className="category-list">{categories.map(cat=>{const {total,offers}=s.m.category[cat];return <div className="category-line" key={cat}><span>{s.t(cat)}</span><div className="progress-track"><div className="progress-fill" style={{width:`${total/s.m.total*100}%`}}><div className="category-offer" style={{width:`${total?offers/total*100:0}%`}}/></div></div><strong>{s.num(total)} / {s.num(offers)}</strong></div>})}</div><div className="category-legend"><span><i style={{background:'var(--teal)'}} aria-hidden="true"/>{s.t('applications')}</span><span><i style={{background:'var(--green)'}} aria-hidden="true"/>{s.t('offers')}</span></div></>;
}
function Ledger({s}) {
  if(!s.ready||!s.cases.length)return <Empty s={s} symbol="▤"/>;
  const cases=[...s.cases].sort((a,b)=>(s.caseDate(b)||'').localeCompare(s.caseDate(a)||''));
  return <div className="table-wrap" tabIndex="0" role="region" aria-label={s.t('ledger')}><table><thead><tr>{['company','role','date','category','invitations','attended','status'].map(key=><th key={key} scope="col">{s.t(key)}</th>)}</tr></thead><tbody>{cases.map((c,i)=><tr key={`${c.id}-${i}`}><td data-label={s.t('company')}>{c.company||'—'}</td><td data-label={s.t('role')}>{c.role||'—'}</td><td data-label={s.t('date')}>{s.dateFmt(s.caseDate(c))}</td><td data-label={s.t('category')}>{s.t(c.category)}</td><td data-label={s.t('invitations')}>{s.num(c.interviews.length)}</td><td data-label={s.t('attended')}>{s.num(attended(c))}</td><td data-label={s.t('status')}><span className={`status-pill status-${c.status}`}><i aria-hidden="true"/>{s.t(c.status)}</span></td></tr>)}</tbody></table></div>;
}
const $=id=>document.getElementById(id);
let root;
const targets=[['monthlyChart',Monthly],['outcomeChart',Outcomes],['pipelineChart',Pipeline],['categoryChart',Categories],['ledgerBody',Ledger]];
function Dashboard({s}) {
  return <>{createPortal(<Metrics s={s}/>,document.querySelector('.kpis'))}{targets.map(([id,Panel])=>createPortal(<Panel s={s}/>, $(id), id))}</>;
}
window.CareerTraceReact={render(s){
  if(!root){ const host=$('react-root'); if(!host)throw new Error('React host missing'); document.querySelector('.kpis').replaceChildren(); for(const [id] of targets)$(id).replaceChildren(); root=createRoot(host); }
  flushSync(()=>root.render(<Dashboard s={s}/>));
  document.documentElement.dataset.ui='react';
}};
