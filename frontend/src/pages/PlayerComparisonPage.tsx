import { useState, useMemo } from 'react'
import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { EChart } from '../components/charts/EChart'
import { Loading, Empty } from '../components/ui/States'
import { baseChartOpts, fmt, posBadgeClass } from '../lib/theme'
import type { PlayerRow } from '../types/api'

const CMP = [
  { key: 'goals', label: 'Goals' }, { key: 'assists', label: 'Assists' },
  { key: 'goals_p90', label: 'G/90' }, { key: 'assists_p90', label: 'A/90' },
  { key: 'xg', label: 'xG' }, { key: 'xa', label: 'xA' },
  { key: 'shot_conversion', label: 'Shot Conv %' }, { key: 'pass_accuracy', label: 'Pass Acc %' },
  { key: 'defensive_actions_p90', label: 'Def Acts/90' }, { key: 'rating', label: 'Rating' },
] as const

export function PlayerComparisonPage() {
  const { filters } = useFilters()
  const [s1, setS1] = useState(''); const [s2, setS2] = useState('')
  const [id1, setId1] = useState<number|null>(null); const [id2, setId2] = useState<number|null>(null)
  const all = useApi<{total:number;players:PlayerRow[]}>(() => api.players(filters,500,0), [JSON.stringify(filters)])
  const cmp = useApi<PlayerRow[]>(() => (id1&&id2)?api.comparePlayers([id1,id2],filters):Promise.resolve([]),[id1,id2,JSON.stringify(filters)])
  const f1 = useMemo(() => !all.data?.players||!s1?[]:all.data.players.filter(p=>p.player_name.toLowerCase().includes(s1.toLowerCase())).slice(0,15),[all.data,s1])
  const f2 = useMemo(() => !all.data?.players||!s2?[]:all.data.players.filter(p=>p.player_name.toLowerCase().includes(s2.toLowerCase())).slice(0,15),[all.data,s2])
  const p1 = cmp.data?.find(p=>p.player_id===id1), p2 = cmp.data?.find(p=>p.player_id===id2)

  const barOpt = (): any => { if(!p1||!p2) return {};return{...baseChartOpts(),legend:{data:[p1.player_name,p2.player_name],textStyle:{color:'#a1a1aa'},top:4},xAxis:{...baseChartOpts().xAxis,type:'category',data:CMP.map(m=>m.label),axisLabel:{color:'#a1a1aa',fontSize:10,rotate:30}},yAxis:{type:'value',...baseChartOpts().yAxis},tooltip:{trigger:'axis'},series:[{name:p1.player_name,type:'bar',data:CMP.map(m=>(p1 as any)[m.key]??0),itemStyle:{color:'#38bdf8',borderRadius:[4,4,0,0]},barGap:'10%'},{name:p2.player_name,type:'bar',data:CMP.map(m=>(p2 as any)[m.key]??0),itemStyle:{color:'#f59e0b',borderRadius:[4,4,0,0]}}]}}
  const radarOpt = (): any => { if(!p1||!p2) return {};const rm=[{key:'goals_p90',label:'G/90',max:1.5},{key:'assists_p90',label:'A/90',max:1},{key:'xg_p90',label:'xG/90',max:1.5},{key:'shot_conversion',label:'Shot Conv',max:50},{key:'pass_accuracy',label:'Pass Acc',max:100},{key:'defensive_actions_p90',label:'Def/90',max:15}];return{...baseChartOpts(),radar:{indicator:rm.map(m=>({name:m.label,max:m.max})),axisLine:{lineStyle:{color:'rgba(63,63,70,0.8)'}},splitLine:{lineStyle:{color:'rgba(63,63,70,0.6)'}},splitArea:{show:false},axisName:{color:'#a1a1aa',fontSize:10}},legend:{data:[p1.player_name,p2.player_name],textStyle:{color:'#a1a1aa'},bottom:0},series:[{type:'radar',data:[{value:rm.map(m=>(p1 as any)[m.key]??0),name:p1.player_name,areaStyle:{color:'rgba(56,189,248,0.18)'},lineStyle:{color:'#38bdf8'},itemStyle:{color:'#38bdf8'}},{value:rm.map(m=>(p2 as any)[m.key]??0),name:p2.player_name,areaStyle:{color:'rgba(245,158,11,0.18)'},lineStyle:{color:'#f59e0b'},itemStyle:{color:'#f59e0b'}}]}]}}

  const Sel = ({label,search,setSearch,setId,list,sid}:{label:string;search:string;setSearch:(v:string)=>void;setId:(v:number|null)=>void;list:PlayerRow[];sid:number|null}) => (
    <div className="card" style={{flex:1}}>
      <div style={{fontSize:13,fontWeight:700,marginBottom:8,color:'var(--accent)'}}>{label}</div>
      <input type="text" placeholder="Type to search…" value={search} onChange={e=>{setSearch(e.target.value);setId(null)}} style={{width:'100%',background:'var(--bg-canvas)',border:'1px solid var(--border)',color:'var(--text-primary)',borderRadius:6,padding:'7px 10px',fontSize:12,marginBottom:6,outline:'none'}} />
      <div style={{maxHeight:180,overflowY:'auto'}}>{list.map(p=>(
        <div key={p.player_id} onClick={()=>{setId(p.player_id);setSearch(p.player_name)}} style={{padding:'6px 8px',cursor:'pointer',borderRadius:4,fontSize:12,background:sid===p.player_id?'var(--bg-hover)':'transparent',color:sid===p.player_id?'var(--accent)':'var(--text-primary)'}}>
          {p.player_name} <span style={{color:'var(--text-secondary)'}}>({p.team})</span>
        </div>
      ))}</div>
    </div>
  )

  return (
    <div>
      <h1 style={{fontSize:22,fontWeight:800,marginBottom:20}}>Player Comparison</h1>
      <div style={{display:'flex',gap:16,marginBottom:20}}>
        <Sel label="Player A" search={s1} setSearch={setS1} setId={setId1} list={f1} sid={id1} />
        <Sel label="Player B" search={s2} setSearch={setS2} setId={setId2} list={f2} sid={id2} />
      </div>
      {cmp.loading && <Loading />}
      {p1 && p2 && (<>
        <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:16,marginBottom:16}}>
          {[p1,p2].map((p,i)=>(<div key={p.player_id} className="card" style={{borderLeftColor:i===0?'#38bdf8':'#f59e0b',borderLeftWidth:4}}>
            <div style={{fontSize:18,fontWeight:800}}>{p.player_name}</div>
            <div style={{fontSize:12,color:'var(--text-secondary)',marginBottom:8}}>{p.team} · <span className={posBadgeClass(p.position)}>{p.position}</span> · Age {p.age}</div>
            <div style={{display:'flex',gap:24,fontSize:13}}>
              <div><span style={{color:'var(--text-secondary)'}}>Goals:</span> <strong>{p.goals}</strong></div>
              <div><span style={{color:'var(--text-secondary)'}}>Assists:</span> <strong>{p.assists}</strong></div>
              <div><span style={{color:'var(--text-secondary)'}}>Rating:</span> <strong style={{color:'var(--accent)'}}>{fmt(p.rating,2)}</strong></div>
            </div>
          </div>))}
        </div>
        <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:16,marginBottom:16}}>
          <div className="card"><div style={{fontSize:14,fontWeight:700,marginBottom:8}}>Metric Comparison</div><EChart option={barOpt()} style={{height:320}} /></div>
          <div className="card"><div style={{fontSize:14,fontWeight:700,marginBottom:8}}>Radar Overlay</div><EChart option={radarOpt()} style={{height:320}} /></div>
        </div>
        <div className="card">
          <div style={{fontSize:14,fontWeight:700,marginBottom:8}}>Detailed Comparison</div>
          <table className="data-table"><thead><tr><th>Metric</th><th>{p1.player_name}</th><th>{p2.player_name}</th><th>Δ</th></tr></thead><tbody>
            {CMP.map(m=>{const v1=(p1 as any)[m.key]??0,v2=(p2 as any)[m.key]??0,d=v1-v2;return(<tr key={m.key}><td style={{color:'var(--text-secondary)'}}>{m.label}</td><td style={{fontWeight:v1>=v2?700:400,color:v1>=v2?'#38bdf8':'var(--text-primary)'}}>{fmt(v1,2)}</td><td style={{fontWeight:v2>=v1?700:400,color:v2>=v1?'#f59e0b':'var(--text-primary)'}}>{fmt(v2,2)}</td><td style={{color:d>0?'#34d399':d<0?'#f87171':'var(--text-secondary)'}}>{d>0?'+':''}{fmt(d,2)}</td></tr>)})}
          </tbody></table>
        </div>
      </>)}
    </div>
  )
}
