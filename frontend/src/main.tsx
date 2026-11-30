import React, {useEffect,useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";
type Status = "Applied"|"Interview"|"Offer"|"Rejected";
type Draft = {company:string;position:string;status:Status;applied_on:string;notes:string;interview_at:string|null};
type Item = Draft & {id:number};
const statuses:Status[]=["Applied","Interview","Offer","Rejected"];
const blank=():Draft=>({company:"",position:"",status:"Applied",applied_on:new Date().toISOString().slice(0,10),notes:"",interview_at:null});
function localDateTime(value:string){const d=new Date(value);return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16);}
function App(){
 const [token,setToken]=useState(""); const [email,setEmail]=useState(""); const [password,setPassword]=useState("");
 const [items,setItems]=useState<Item[]>([]); const [draft,setDraft]=useState<Draft>(blank); const [editing,setEditing]=useState<number|null>(null);
 const [board,setBoard]=useState(false); const [error,setError]=useState(""); const [query,setQuery]=useState(""); const [filter,setFilter]=useState("All"); const [busy,setBusy]=useState(false);
 async function api<T>(path:string,method="GET",body?:unknown):Promise<T>{
  const response=await fetch("/api"+path,{method,headers:{"Content-Type":"application/json",...(token?{Authorization:"Bearer "+token}:{})},body:body===undefined?undefined:JSON.stringify(body)});
  if(response.status===401 && token){setToken("");setItems([]);}
  if(!response.ok){const data=await response.json().catch(()=>({}));throw new Error(typeof data.detail==="string"?data.detail:"Request failed ("+response.status+")");}
  return response.status===204?undefined as T:await response.json();
 }
 async function run(action:()=>Promise<void>){setBusy(true);setError("");try{await action();}catch(e){setError(e instanceof Error?e.message:"Unexpected error");}finally{setBusy(false);}}
 async function refresh(){setItems(await api<Item[]>("/applications"));}
 useEffect(()=>{if(token)void run(refresh);},[token]);
 async function auth(register:boolean){await run(async()=>{const result=await api<{access_token:string}>("/auth/"+(register?"register":"login"),"POST",{email,password});setToken(result.access_token);setPassword("");});}
 function reset(){setEditing(null);setDraft(blank());}
 const visible=items.filter(i=>(filter==="All"||i.status===filter)&&(i.company+" "+i.position).toLowerCase().includes(query.toLowerCase()));
 return <main><header><div><small>YOUR CAREER WORKSPACE</small><h1>CareerPilot</h1></div>{token&&<button onClick={()=>{setToken("");setItems([]);reset();setError("");}}>Sign out</button>}</header>
 {error&&<p role="alert" className="error">{error}</p>}
 {!token?<section className="panel login"><h2>Start your next chapter</h2><form onSubmit={e=>{e.preventDefault();void auth(false);}}><label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Password<input type="password" minLength={10} required value={password} onChange={e=>setPassword(e.target.value)}/></label><button disabled={busy}>Sign in</button><button type="button" disabled={busy} onClick={()=>void auth(true)}>Create account</button></form></section>:<>
 <section className="overview"><h2>Application overview</h2><p>{items.length} total applications · {items.length ? Math.round(items.filter(i=>i.status==="Offer").length/items.length*100):0}% offer rate</p></section><section className="stats">{statuses.map(s=><article key={s}><small>{s}</small><strong>{items.filter(i=>i.status===s).length}</strong></article>)}</section>
 <section className="panel"><h2>Upcoming interviews</h2>{items.filter(i=>i.interview_at&&new Date(i.interview_at).getTime()>=Date.now()).sort((a,b)=>a.interview_at!.localeCompare(b.interview_at!)).map(i=><p key={i.id}>{i.company} — {i.position} · {new Date(i.interview_at!).toLocaleString()}</p>)}{!items.some(i=>i.interview_at&&new Date(i.interview_at).getTime()>=Date.now())&&<p>No upcoming interviews.</p>}</section><div className="view-switch"><button aria-pressed={!board} onClick={()=>setBoard(false)}>List view</button><button aria-pressed={board} onClick={()=>setBoard(true)}>Kanban view</button></div>{board&&<section className="kanban">{statuses.map(status=><div className="panel" key={status}><h2>{status}</h2>{items.filter(i=>i.status===status).map(i=><article className="board-card" key={i.id}><strong>{i.position}</strong><p>{i.company}</p><select aria-label={"Move "+i.position} disabled={busy} value={i.status} onChange={e=>{const next=e.target.value;void run(async()=>{await api("/applications/"+i.id,"PUT",{company:i.company,position:i.position,applied_on:i.applied_on,notes:i.notes,interview_at:i.interview_at,status:next});await refresh();});}}>{statuses.map(s=><option key={s}>{s}</option>)}</select></article>)}</div>)}</section>}<div className="workspace"><section className="panel"><h2>{editing===null?"New application":"Edit application"}</h2><form onSubmit={e=>{e.preventDefault();void run(async()=>{await api("/applications"+(editing===null?"":"/"+editing),editing===null?"POST":"PUT",draft);reset();await refresh();});}}>
 <label>Company<input required maxLength={150} value={draft.company} onChange={e=>setDraft({...draft,company:e.target.value})}/></label>
 <label>Position<input required maxLength={150} value={draft.position} onChange={e=>setDraft({...draft,position:e.target.value})}/></label>
 <label>Status<select value={draft.status} onChange={e=>setDraft({...draft,status:e.target.value as Status})}>{statuses.map(s=><option key={s}>{s}</option>)}</select></label>
 <label>Application date<input type="date" required value={draft.applied_on} onChange={e=>setDraft({...draft,applied_on:e.target.value})}/></label>
 <label>Interview date and time<input type="datetime-local" value={draft.interview_at?localDateTime(draft.interview_at):""} onChange={e=>setDraft({...draft,interview_at:e.target.value?new Date(e.target.value).toISOString():null})}/></label><label>Notes<textarea maxLength={10000} value={draft.notes} onChange={e=>setDraft({...draft,notes:e.target.value})}/></label>
 <button disabled={busy}>Save application</button>{editing!==null&&<button type="button" onClick={reset}>Cancel</button>}</form></section>
 <section className="panel"><h2>Applications <small>({visible.length})</small></h2><div className="filters"><input aria-label="Search applications" placeholder="Search company or role" value={query} onChange={e=>setQuery(e.target.value)}/><select aria-label="Filter status" value={filter} onChange={e=>setFilter(e.target.value)}>{["All",...statuses].map(s=><option key={s}>{s}</option>)}</select></div>
 {visible.length===0&&<p>No matching applications.</p>}{visible.map(i=><article className="application" key={i.id}><div><small>{i.status} · {i.applied_on}</small><h3>{i.position}</h3><p>{i.company}</p>{i.interview_at&&<p>Interview: {new Date(i.interview_at).toLocaleString()}</p>}<p className="notes">{i.notes}</p></div><div className="actions"><button disabled={busy} onClick={()=>{setEditing(i.id);setDraft({company:i.company,position:i.position,status:i.status,applied_on:i.applied_on,notes:i.notes,interview_at:i.interview_at});}}>Edit</button><button disabled={busy} onClick={()=>{if(confirm("Delete this application?"))void run(async()=>{await api("/applications/"+i.id,"DELETE");if(editing===i.id)reset();await refresh();});}}>Delete</button></div></article>)}</section></div></>}
 </main>;
}
createRoot(document.getElementById("root")!).render(<App/>);
