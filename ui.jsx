import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'

const days=['Monday','Tuesday','Wednesday','Thursday','Friday']
const times=['08:00','09:30','11:00','13:00']
const when=t=>days[Math.floor(t/4)]+' '+times[t%4]
const slots=Array.from({length:20},(_,i)=>when(i))
const names=Object.keys

async function api(path,body){
 const res=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{})
 const out=await res.json()
 if(!res.ok)throw Error(out.error||'Request failed')
 return out
}
function download(name,text){
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}))
 link.download=name
 link.click()
 setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}
function csv(rows){
 const quote=x=>'"'+String(x).replaceAll('"','""')+'"'
 download('schedule.csv','\uFEFF'+[['Day','Time','Section','Course','Instructor','Room'],...rows.map(({t,s,c,f,r})=>[days[Math.floor(t/4)],times[t%4],s,c,f,r])].map(row=>row.map(quote).join(',')).join('\r\n'))
}
function Select({items,value,onChange,label}){
 return <select aria-label={label} value={value} onChange={e=>onChange(e.target.value)}>{items.map(x=><option key={x}>{x}</option>)}</select>
}
function Editor({data,save,busy}){
 const [draft,set]=useState(data)
 const [tab,pick]=useState('classes')
 const [name,type]=useState('')
 const update=(key,val)=>set({...draft,[key]:val})
 const rows=draft.classes
 const remove=i=>update('classes',rows.filter((_,j)=>i!==j))
 function add(){
  const key=name.trim()
  if(!key||Object.hasOwn(draft[tab],key))return
  update(tab,{...draft[tab],[key]:tab==='teachers'?[0,1]:35})
  type('')
 }
 return <section><div className="bar"><div className="tabs">{['classes','rooms','sections','teachers','blocked'].map(x=><button key={x} className={tab===x?'active':''} onClick={()=>{pick(x);type('')}}>{x}</button>)}</div>
 <button className="primary" disabled={busy} onClick={()=>save({data:draft})}>Generate timetable</button></div>
 {tab==='classes'?<>
 <p>Each row is one weekly meeting. Repeat a course to schedule it on separate days.</p>
 <button onClick={()=>update('classes',[[names(draft.sections)[0],'',names(draft.teachers)[0]],...rows])}>+ Add meeting</button>
 {rows.map(([s,c,f],i)=>{
 const edit=(col,v)=>update('classes',rows.map((r,j)=>i===j?r.map((x,k)=>k===col?v:x):r))
 return <div className="edit" key={i}><Select label="Section" items={names(draft.sections)} value={s} onChange={v=>edit(0,v)}/><input aria-label="Course" placeholder="Course name" value={c} onChange={e=>edit(1,e.target.value)}/><Select label="Instructor" items={names(draft.teachers)} value={f} onChange={v=>edit(2,v)}/><button onClick={()=>remove(i)}>Remove</button></div>
 })}</>:tab==='blocked'?<>
 <p>Click a meeting on the timetable to block a room or teacher. Remove a block here and generate again to reopen the period.</p>
 {draft.blocked.map(([x,t],i)=><div className="edit" key={i}>{x} · {when(t)} <button onClick={()=>update(tab,draft.blocked.filter((_,j)=>i!==j))}>Remove</button></div>)}</>:<>
 <p>{tab==='teachers'?'Select the preferred start times for each teacher.':tab==='rooms'?'Set the number of seats in each room.':'Set the number of students in each section.'} Remove linked meetings and blocks before deleting a resource.</p>
 <div className="edit"><input placeholder="New name" value={name} onChange={e=>type(e.target.value)}/><button onClick={add}>+ Add</button></div>
 {Object.entries(draft[tab]).map(([key,val])=>{
 const change=v=>update(tab,{...draft[tab],[key]:v})
 const linked=rows.some(r=>tab==='teachers'?r[2]===key:tab==='sections'&&r[0]===key)||draft.blocked.some(b=>b[0]===key)
 return <div key={key} className="edit"><b>{key}</b>{tab==='teachers'?times.map((time,i)=><label key={time}><input type="checkbox" checked={val.includes(i)} onChange={()=>change(val.includes(i)?val.filter(p=>p!==i):[...val,i])}/>{time}</label>):<input aria-label={key} type="number" min="1" value={val} onChange={e=>change(+e.target.value)}/>}
 <button disabled={linked||names(draft[tab]).length===1} onClick={()=>update(tab,Object.fromEntries(Object.entries(draft[tab]).filter(([k])=>k!==key)))}>Remove</button></div>
 })}</>}
 </section>
}

function App(){
 const [run,setRun]=useState(null),[page,go]=useState('Timetable'),[section,select]=useState('')
 const [busy,wait]=useState(false),[error,warn]=useState(''),[choice,pick]=useState(null),[moves,record]=useState([])
 function show(out){
  setRun(out)
  if(!Object.hasOwn(out.data.sections,section))select(names(out.data.sections)[0])
  go('Timetable');pick(null);warn('')
 }
 async function solve(body){
  wait(true);warn('')
  try{
   const out=await api('/solve',body)
   record(body.repair?out.optimized.plan.flatMap(([t,r],i)=>{
    const [p,q]=run.optimized.plan[i]
    return p===t&&q===r?[]:[out.data.classes[i].slice(0,2).join(' · ')+' moved from '+when(p)+' ('+q+') to '+when(t)+' ('+r+')']
   }):[])
   show(out)
   window.scrollTo(0,0)
  }catch(e){warn(e.message);window.scrollTo(0,0)}finally{wait(false)}
 }
 useEffect(()=>{api('/latest').then(async x=>x?show(x):solve({data:await api('/sample')})).catch(e=>warn(e.message))},[])
 if(!run)return <main>{error||'Preparing your first week…'}</main>
 const {data:d,optimized:a,baseline:b}=run
 const subjects=[...new Set(d.classes.map(r=>r[1]))]
 const rows=a.plan.map(([t,r],i)=>{const [s,c,f]=d.classes[i];return {s,c,f,t,r}}).filter(x=>x.s===section).sort((x,y)=>x.t-y.t)
 const block=x=>solve({repair:run.id,block:[x,choice.t]})
 return <><header><nav><strong><i>◷</i> ChronoAI</strong><div className="tabs">{['Timetable','Edit data','Evaluation'].map(x=><button disabled={busy} key={x} className={x===page?'active':''} onClick={()=>{go(x);pick(null);warn('')}}>{x}</button>)}</div><a href="/Combined.html" target="_blank" rel="noopener">AI + DS</a><a href="/Department.html" target="_blank" rel="noopener">AI department</a><a href="/UMT.html" target="_blank" rel="noopener">UMT pilot ↗</a></nav></header>
 <main><div className="bar"><div><small>ACADEMIC PLANNING &nbsp; / &nbsp; RUN {run.id}</small><h1>{page==='Timetable'?'Weekly timetable':page}</h1></div>
 {page==='Timetable'&&<div className="actions"><button onClick={()=>csv(rows)}>Export CSV ↓</button><button className="primary" onClick={()=>window.print()}>Print / PDF</button></div>}</div>
 {error&&<aside role="alert">{error} Previous schedule kept.</aside>}
 <div hidden={page!=='Edit data'}><Editor key={run.id} data={d} save={solve} busy={busy}/></div>
 {page!=='Edit data'&&<div className="stats">{[['Meetings',a.count],['Conflicts',a.conflicts],['Preferred times',a.hits+' / '+a.count],['Idle periods',a.gaps]].map(([x,v])=><div key={x}>{x}<b>{v}</b></div>)}</div>}
 {page==='Timetable'?<>
 {moves.length>0&&<aside className="success">{moves.map((x,i)=><div key={i}>{x}</div>)}</aside>}
 <section><div className="bar"><div className="tabs">{names(d.sections).map(s=><button className={s===section?'active':''} key={s} onClick={()=>{select(s);pick(null)}}>{s}</button>)}</div><span>{rows.length} meetings · {d.sections[section]} students</span></div>
 {choice&&<aside className="repair"><b>{choice.c} · {when(choice.t)}</b><div className="actions"><button disabled={busy} onClick={()=>block(choice.r)}>Close {choice.r}</button><button disabled={busy} onClick={()=>block(choice.f)}>Mark {choice.f} absent</button><button onClick={()=>pick(null)}>Cancel</button></div></aside>}
 <p>Choose a meeting to block its room or instructor for that period and repair the week.</p>
 <div className="scroll"><table className="week"><thead><tr><th>Time</th>{days.map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>
 {times.map((time,p)=><tr key={time}><th>{time}</th>{days.map((day,j)=>{
 const m=rows.find(x=>x.t===4*j+p)
 return <td key={day}>{m&&<button className={'meeting tone'+subjects.indexOf(m.c)%5} onClick={()=>{pick(m);warn('')}}><b>{m.c}</b><span>{m.f} · {m.r}</span></button>}</td>
 })}</tr>)}</tbody></table></div></section>
 <footer>{d.blocked.length} blocked periods · Manage closures under Edit data → Blocked</footer></>:page==='Evaluation'&&<section><h2>First fit vs. optimized</h2><div className="scroll"><table><thead><tr>{['Method','Scheduled','Conflicts','Preferred','Gaps','Time'].map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>{[b,a].map((m,i)=><tr key={i}><td>{i?'Optimized':'First fit'}</td><td>{m.count} / {d.classes.length}</td><td>{m.conflicts}</td><td>{m.hits} / {m.count}</td><td>{m.gaps}</td><td>{m.ms} ms</td></tr>)}</tbody></table></div>
 <p>Both methods use the same constraints. First fit takes the earliest available period. The optimizer schedules the most constrained meetings first, then improves preferences and gaps. A gap is a free period between two classes on the same day.</p>
 <button onClick={()=>download('result.json',JSON.stringify(run,null,2))}>Save run as JSON</button></section>}
 </main></>
}
createRoot(document.getElementById('root')).render(<App/>)
