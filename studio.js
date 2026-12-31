'use strict'
const $=id=>document.getElementById(id), days=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
const clock=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0')
const mins=s=>Number(s.split(':')[0])*60+Number(s.split(':')[1])
const hours=t=>Math.floor(t/60)+'h '+t%60+'m'
const form=$('meeting').elements, block=$('block').elements
let data, metrics, editing, busy=false, source='Spring 2026 snapshot', changes=[], historyStack=[]
const el=(tag,text,cls)=>{const x=document.createElement(tag);x.textContent=text;if(cls)x.className=cls;return x}
function fill(node,items,value=node.value){
 node.replaceChildren()
 for(const [key,label] of items)node.append(new Option(label,key))
 if(items.some(([k])=>String(k)===value))node.value=value
}
const unique=key=>[...new Set(data.events.map(x=>x[key]).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'en',{numeric:true}))
const stamp=e=>days[e.d].slice(0,3)+' '+clock(e.t)+'–'+clock(e.t+e.l)+' · '+(e.r||'Room unknown')
function message(text,error=false){$('msg').className=error?'error':'';$('msg').textContent=text}
async function api(path,body){
 const r=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{})
 const out=await r.json()
 if(!r.ok)throw Error(out.error||'Action failed')
 return out
}
async function work(fn){
 if(busy)return
 busy=true
 $('editor').close()
 document.querySelector('main').inert=true
 message('Checking the timetable…')
 try{await fn()}catch(err){message(err.message+' Previous schedule retained.',true)}
 finally{busy=false;document.querySelector('main').inert=false;window.scrollTo(0,0)}
}
function commit(next,m,name=source){
 if(data){historyStack.push({data,metrics,source});if(historyStack.length>15)historyStack.shift()}
 data=next;metrics=m;source=name;changes=[];draw()
}
function update(change){
 work(async()=>{
  const next=structuredClone(data);change(next)
  const m=await api('/plan',{data:next,mode:'audit'})
  commit(next,m);message('Updated. '+m.issues.length+' items to review. Save project to keep your edits.')
 })
}
function choose(){
 const prefix='S'+$('sem').value+'-'+$('dept').value
 fill($('group'),unique('g').filter(g=>g.startsWith(prefix)).map(g=>[g,g.split('-')[1]]))
 week()
}
function week(){
 const group=$('group').value
 const rows=data.events.map((e,i)=>({...e,i})).filter(e=>e.g===group).sort((a,b)=>a.t-b.t)
 $('info').textContent=group+' · '+rows.length+' meetings · Select a meeting to edit'
 $('sizeLabel').textContent=group+' students'
 $('size').value=data.sizes[group]||''
 $('week').replaceChildren()
 days.forEach((day,d)=>{
  const col=el('div','','day');col.append(el('h3',day))
  for(const e of rows.filter(x=>x.d===d)){
   const btn=el('button','','event'+(changes.includes(e.i)?' updated':e.l>=150?' lab':''))
   btn.append(el('b',clock(e.t)+' – '+clock(e.t+e.l)),el('span',e.title),el('span',(e.r||'Room unknown')+' · '+(e.f||'Faculty unknown')+(e.move?'':' · Fixed')))
   btn.onclick=()=>edit(e.i);col.append(btn)
  }
  if(col.children.length===1)col.append(el('small','No listed meetings'))
  $('week').append(col)
 })
}
function edit(i){
 editing=i
 const e=data.events[i]
 $('code').textContent=e.g+' / '+(e.c||e.s)
 form.namedItem('title').value=e.title;form.day.value=e.d;form.start.value=clock(e.t);form.lengthMin.value=e.l
 form.roomName.value=e.r;form.faculty.value=e.f;form.movable.checked=e.move;form.movable.disabled=!e.core
 $('editor').showModal()
}
$('meeting').onsubmit=ev=>{
 ev.preventDefault()
 const patch={title:form.namedItem('title').value.trim(),d:+form.day.value,t:mins(form.start.value),l:+form.lengthMin.value,r:form.roomName.value.trim().toUpperCase(),f:form.faculty.value.trim().toUpperCase(),move:form.movable.checked}
 update(x=>Object.assign(x.events[editing],patch))
}
$('cancel').onclick=()=>$('editor').close()
function resources(){fill(block.resource,unique(block.key.value).map(x=>[x,x]))}
function moveRoom(id,choice){
 work(async()=>{
  const e=data.events[id]
  const result=await api('/plan',{mode:'room',index:id,room:choice.room,data})
  const next=structuredClone(data)
  next.events[id].r=choice.room
  const oldCount=metrics.issues.length
  commit(next,result)
  if(e.core){
   const [semester,section]=e.g.split('-')
   $('dept').value=section[0];$('sem').value=semester.slice(1);choose()
   $('group').value=e.g;week()
  }
  $('room').value=choice.room;$('room').onchange()
  const remains=result.issues.some(([a,b])=>a===id||b===id)
  message(e.g+' / '+e.title+' moved from '+(e.r||'unassigned')+' to '+choice.room+' at '+clock(e.t)+'. '+oldCount+' to '+result.issues.length+' review items.'+(remains?' This meeting still needs review.':'')+(!choice.verified?' Verify seating.':'')+' Check equipment before confirming. Undo is available.')
 })
}
function roomList(id,reason){
 const rooms=metrics.rooms[id]||[]
 const panel=el('div','','roomList')
 const size=data.sizes[data.events[id].g]
 panel.append(el('b',rooms.length+' free room'+(rooms.length===1?'':'s')+(size?' / '+size+' students':'')))
 if(/Section|Instructor/.test(reason))panel.append(el('p','A room change cannot resolve a section or instructor conflict.'))
 if(!rooms.length)panel.append(el('p','No alternative fits the known limits for the full period. Try another time.'))
 const more=el('details','')
 more.append(el('summary','Show '+(rooms.length-2)+' more rooms'))
 rooms.forEach((choice,n)=>{
  const button=el('button','','roomChoice')
  button.type='button'
  const label=choice.verified?choice.seats+' seats / fits':choice.seats?choice.seats+' seats / check group size':'Check capacity'
  button.append(el('b','Use '+choice.room),el('span',label+(choice.familiar?' / same course':'')))
  button.onclick=()=>moveRoom(id,choice)
  ;(n<2?panel:more).append(button)
 })
 if(rooms.length>2)panel.append(more)
 return panel
}
function draw(){
 $('source').textContent=source+' · '+data.events.filter(x=>x.core).length+' section entries · '+metrics.unknown+' with unverified capacity · Save before closing'
 $('stats').replaceChildren()
 for(const [v,label] of [[hours(metrics.minutes),'Combined weekly gaps'],[metrics.issues.length,'Items to review'],[data.missing.length,'Untimed rows'],[data.blocks.length,'Availability blocks']]){
  const tile=el('div','');tile.append(el('b',v),el('span',label));$('stats').append(tile)
 }
 $('undo').disabled=!historyStack.length
 $('issues').replaceChildren()
 const priority=r=>['Room overlap','Room unavailable','Too few seats'].includes(r)?0:r.includes('Room')?1:2
 for(const [i,j,reason] of [...metrics.issues].sort((a,b)=>priority(a[2])-priority(b[2]))){
  const box=el('div','');box.append(el('b',reason))
  for(const id of [i,j].filter(x=>x!==null)){
   const e=data.events[id],btn=el('button',e.g+' · '+e.title+' · '+stamp(e),'issue')
   btn.onclick=()=>edit(id);box.append(btn,roomList(id,reason))
  }
  $('issues').append(box)
 }
 if(!metrics.issues.length)$('issues').append(el('p','No conflicts detected in known constraints.'))
 $('missing').replaceChildren()
 for(const [g,title] of data.missing)$('missing').append(el('li',g+' · '+title))
 $('pending').textContent=data.missing.length+' rows without a listed time'
 $('blocks').replaceChildren()
 data.blocks.forEach((b,i)=>{
  const btn=el('button',b.name+' · '+days[b.day].slice(0,3)+' '+clock(b.start)+'–'+clock(b.end)+' ×')
  btn.onclick=()=>update(x=>x.blocks.splice(i,1));$('blocks').append(btn)
 })
 for(const [id,k] of [['rooms','r'],['teachers','f'],['room','r']])fill($(id),unique(k).map(x=>[x,x]))
 $('room').onchange();resources();choose()
 $('diff').hidden=!changes.length
}
$('room').onchange=()=>{$('seats').value=data.caps[$('room').value]||''}
$('dept').onchange=$('sem').onchange=choose;$('group').onchange=week
block.key.onchange=resources
$('block').onsubmit=ev=>{
 ev.preventDefault()
 const b={key:block.key.value,name:block.resource.value,day:+block.day.value,start:mins(block.from.value),end:mins(block.to.value)}
 update(x=>x.blocks.push(b))
}
$('capacity').onsubmit=ev=>{
 ev.preventDefault()
 update(x=>{for(const [obj,key,id] of [[x.sizes,$('group').value,'size'],[x.caps,$('room').value,'seats']]){
 if($(id).value)obj[key]=+$(id).value;else delete obj[key]
 }})
}
$('undo').onclick=()=>{
 if(!historyStack.length)return
 const old=historyStack.pop();data=old.data;metrics=old.metrics;source=old.source;changes=[];draw();message('Previous version restored.')
}
function solve(mode){
 work(async()=>{
  message('Searching for feasible changes…')
  const out=await api('/plan',{mode,data})
  const old=data
  if(out.moved.length){
   const {events,before,moved,...summary}=out
   commit({...data,events},summary)
   changes=moved
   $('changes').replaceChildren()
   for(const i of changes){
    const a=old.events[i],b=events[i]
    $('changes').append(el('li',a.g+' · '+a.title+' · '+stamp(a)+' → '+stamp(b)))
   }
   draw();$('diff').open=true
  }
  if(!out.moved.length && out.issues.length){message('Automatic repair could not move these meetings. Select Preview time fixes to check other days and fixed classes.');return}
  message(out.status+' · '+out.moved.length+' moved · '+out.before.issues.length+' → '+out.issues.length+' review items · '+hours(out.before.minutes)+' → '+hours(out.minutes)+' gaps')
 })
}
$('repair').onclick=()=>solve('repair');$('compact').onclick=()=>solve('compact')
function download(file,content){
 const link=el('a','');link.href=URL.createObjectURL(new Blob([content]));link.download=file;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1500)
}
$('save').onclick=()=>download('ChronoAI-project.json',JSON.stringify(data))
$('export').onclick=()=>{
 const rows=[['Group','Day','Start','End','Course','Faculty','Room'],...data.events.map(e=>[e.g,days[e.d],clock(e.t),clock(e.t+e.l),e.title,e.f,e.r])]
 const quote=x=>'"'+String(x).replace(/^[\s]*[=+@-]/,v=>"'"+v).replaceAll('"','""')+'"'
 download('ChronoAI-week.csv','\uFEFF'+rows.map(r=>r.map(quote).join(',')).join('\r\n'))
}
$('print').onclick=()=>window.print()
for(const [button,id] of [['open','file'],['restore','json']]){
 $(button).onclick=()=>$(id).click()
 $(id).onchange=()=>{
  const f=$(id).files[0];if(!f)return
  $(id).value=''
  work(async()=>{
   if(f.size>2000000)throw Error('Select a file under 2 MB.')
   let next
   if(id==='file'){
    const bytes=new Uint8Array(await f.arrayBuffer());let bin=''
    for(let i=0;i<bytes.length;i+=8192)bin+=String.fromCharCode(...bytes.slice(i,i+8192))
    next=await api('/import',{xlsx:btoa(bin)})
   }else next=JSON.parse(await f.text())
   if(!Array.isArray(next.missing)||!next.missing.every(Array.isArray))throw Error('Invalid project')
   const m=await api('/plan',{mode:'audit',data:next})
   commit(next,m,f.name);message('Loaded '+f.name+'. The previous version is available through Undo.')
  })
 }
}
fill($('sem'),Array.from({length:8},(_,i)=>[String(i+1),'Semester '+(i+1)]),'4')
for(const field of [form.day,block.day])fill(field,days.map((d,i)=>[String(i),d]))
work(async()=>{
 const next=await api('/real')
 $('engine').textContent=next.engine?'● OR-Tools CP-SAT':'● Local search'
 const m=await api('/plan',{mode:'audit',data:next})
 commit(next,m);$('group').value='S4-A9';week()
 message(next.engine?'':'Local search active. Run Enable-Solver.bat once for OR-Tools.')
})

$('preview').onclick=()=>work(async()=>{
 const out=await api('/plan',{mode:'preview',data})
 if(!out.moved.length){
  message(out.issues.length?'No safe single time changes found. Check rooms and capacity.':'No review items remain.')
  return
 }
 message('Preview only. Your schedule is unchanged.')
 $('impact').textContent=out.before.issues.length+' to '+out.issues.length+' review items. Weekly gaps: '+hours(out.before.minutes)+' to '+hours(out.minutes)+'.'
 $('moves').replaceChildren()
 for(const i of out.moved){
  const a=data.events[i]
  $('moves').append(el('li',a.g+' / '+a.s+' '+a.title+' | '+stamp(a)+' to '+stamp(out.events[i])+(!a.move?' / Fixed':'')+(!a.f?' / Instructor unknown':'')))
 }
 $('cancelTimes').onclick=()=>$('proposal').close()
 $('applyTimes').onclick=()=>{
  $('proposal').close()
  const {events,moved,before,...summary}=out
  commit({...data,events},summary)
  changes=moved
  $('changes').replaceChildren(...Array.from($('moves').children,x=>x.cloneNode(true)))
  draw()
  message(moved.length+' meetings moved. '+summary.issues.length+' review items remain. Undo is available. Save project to keep changes.')
 }
 $('proposal').showModal()
})
