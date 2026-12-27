// Browser counterpart of tools/physics.py; cross-language parity is tested in tests/.
(function (root) {
  'use strict';
  function cooling(m, u, Ts, Ta) {
    const pts = m.flow_table.slice().sort((a,b) => a[0]-b[0]);
    let lpm = pts[0][1];
    for (let i=1; i<pts.length && Ts>pts[0][0]; i++) {
      const [x,y]=pts[i], [x0,y0]=pts[i-1];
      lpm = y0+(y-y0)*Math.min(1,(Ts-x0)/(x-x0));
      if (Ts<=x) break;
    }
    const rackKw=m.rack_kw_max*u, itKw=rackKw*m.compute_racks+m.other_it_kw*(0.4+0.6*u);
    const liqKw=rackKw*m.compute_racks*m.liquid_frac, airKw=itKw-liqKw;
    const totalLpm=lpm*m.compute_racks, dT=totalLpm>0 ? liqKw*60/(4.184*totalLpm) : 0;
    const Tret=Ts+dT, htSupply=Ts-m.cdu_approach_k, htReturn=htSupply+(dT>1e-6?dT:10);
    const freeL=Ta+m.free_approach_k<=htSupply, freeA=Ta+m.free_approach_k<=m.lt_supply_c;
    const pumpKw=itKw*m.pump_overhead;
    const rejectKw=liqKw*(m.free_fan_overhead+(freeL?0:1/m.ht_chiller_cop))
      +airKw*(m.free_fan_overhead+(freeA?0:1/m.lt_chiller_cop));
    const coolingKw=rejectKw+pumpKw+airKw*m.fanwall_overhead;
    const loss=itKw*m.elec_loss_frac, other=itKw*m.misc_frac, facKw=itKw+coolingKw+loss+other;
    const pue=itKw>0?facKw/itKw:1;
    const htFlow=dT>1e-6?totalLpm:liqKw*60/(4.184*10);
    const stops=[
      {temp_c:Ts+0.5*dT+10*u,flow_lpm:totalLpm,heat_kw:liqKw},
      {temp_c:Tret,flow_lpm:totalLpm,heat_kw:liqKw,note:`${lpm.toFixed(1)} L/min per rack across ${m.compute_racks} NVL72 racks (Q = m*cp*dT).`},
      {temp_c:htReturn,flow_lpm:htFlow,heat_kw:liqKw},
      {temp_c:htSupply,flow_lpm:htFlow,heat_kw:liqKw,note:`High-temp loop to yard; pump power ${pumpKw.toFixed(1)} kW.`},
      {temp_c:Math.max(Ta+m.free_approach_k,htSupply),flow_lpm:htFlow,heat_kw:itKw,
        mode:freeL?'free-cooling':'mechanical-assist',note:`HT loop in ${freeL?'free-cooling':'mechanical'} mode; LT air loop in ${freeA?'free-cooling':'mechanical'} mode.`},
      {temp_c:Ta,flow_lpm:0,heat_kw:facKw,pue,note:`Total facility heat rejected to ambient air (${Ta.toFixed(1)} C) at PUE ${pue.toFixed(3)}.`}
    ];
    return {u,Ts,Ta,rackKw,itKw,liqKw,airKw,lpm,totalLpm,dT,Tret,htSupply,htReturn,freeL,freeA,coolingKw,facKw,pue,loss,other,stops};
  }
  function size(p) {
    if (p[8]<0) return p.slice(4,7);
    const s=[p[4],p[4],p[4]]; s[p[8]]=p[5]; return s;
  }
  function bounds(parts) {
    const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
    for (const p of parts) {
      const s=size(p), a=p[7]*Math.PI/180,c=Math.abs(Math.cos(a)),sn=Math.abs(Math.sin(a));
      const h=[(c*s[0]+sn*s[2])/2,s[1]/2,(sn*s[0]+c*s[2])/2];
      for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p[k+1]-h[k]);hi[k]=Math.max(hi[k],p[k+1]+h[k]);}
    }
    return {lo,hi};
  }
  // Ray intersection with an oriented part box AND the visible world-space half-plane.
  function rayHit(p,o,d,clipY) {
    const s=size(p),a=-p[7]*Math.PI/180,c=Math.cos(a),sn=Math.sin(a);
    const ro=o.map((v,k)=>v-p[k+1]);
    const r=[ro[0]*c+ro[2]*sn,ro[1],-ro[0]*sn+ro[2]*c];
    const v=[d[0]*c+d[2]*sn,d[1],-d[0]*sn+d[2]*c];
    let t0=0,t1=Infinity;
    for(let k=0;k<3;k++) {
      if(Math.abs(v[k])<1e-9){if(Math.abs(r[k])>s[k]/2)return Infinity;continue;}
      let a0=(-s[k]/2-r[k])/v[k],a1=(s[k]/2-r[k])/v[k];
      if(a0>a1)[a0,a1]=[a1,a0]; t0=Math.max(t0,a0);t1=Math.min(t1,a1);
    }
    if(Math.abs(d[1])<1e-9){if(o[1]>clipY)return Infinity;}
    else if(d[1]>0)t1=Math.min(t1,(clipY-o[1])/d[1]);
    else t0=Math.max(t0,(clipY-o[1])/d[1]);
    return t0<=t1?t0:Infinity;
  }
  // RD115 rev 0 pp. 2–3. Compare steady IT UPS output only. No inference
  // about actual feeder assignments, overload duration or cooling capacity.
  function rd115Sharing(scene, live, excessPct) {
    if (scene?.id !== 'schneider-rd115-rapidscale') return null;
    const p = scene.meta?.params, power = scene.meta?.power, counts = scene.counts;
    if (![3, 4].includes(live) || !Number.isFinite(excessPct) || excessPct < 0 || excessPct > 20)
      throw new RangeError('Expected 3 or 4 IT trains and 0–20% above the mean');
    if (power?.twin !== scene.id || p?.it_trains !== 4 || p.ai_racks !== 56 || counts?.ptmod !== p.it_trains ||
        !Number.isInteger(p.ups_per_train) || p.ups_per_train <= 0 || !Number.isFinite(p.ups_kw) ||
        counts.ups !== p.it_trains * p.ups_per_train || counts.busbar !== p.ai_racks ||
        counts.netrack !== 32 || !Number.isFinite(p.net_kw) || p.net_kw <= 0 || !Array.isArray(power.cases)) return null;
    const ratingKw = p.ups_per_train * p.ups_kw;
    if (!Number.isFinite(ratingKw) || ratingKw <= 0) return null;

    // Use the existing balanced studies, excluding mechanical outages and
    // the deliberately uncurtailed 56-rack IT-train-out counterexample.
    function study(mode, rackKw) {
      const cases = power.cases.filter(c => c?.rack_kw === rackKw &&
        (live === 4 ? c.out === null : typeof c.out === 'string' && c.out.startsWith('IT-') && c.active_racks < p.ai_racks));
      const racks = cases[0]?.active_racks;
      if (!Number.isInteger(racks) || racks <= 0 || racks > p.ai_racks ||
          !Number.isFinite(rackKw) || rackKw <= 0 ||
          !cases.every(c => c.active_racks === racks && c.ups_kw_per_train === ratingKw &&
            c.it_kw === racks * rackKw + p.net_kw &&
            Array.isArray(c.trains) && c.trains.filter(t => /^IT-/.test(t?.train)).length === live)) return null;
      return {mode, racks, rackKw};
    }
    // MaxLPS is a vendor estimate, absent from the load-flow cases.
    // Page 2 specifies at least three IT trains. Four is a sharing sensitivity.
    const modes = [study('Max-Q', p.ai_kw_maxq), study('Max-P', p.ai_kw_maxp),
      {mode:'MaxLPS', racks:p.ai_racks, rackKw:156}];
    if (modes.some(m => !m)) return null;
    return {ratingKw, networkKw:p.net_kw, modes:modes.map(m => {
      const itKw = m.racks * m.rackKw + p.net_kw;
      const meanKw = itKw / live;
      const busiestKw = meanKw * (1 + excessPct / 100);
      const otherKw = (itKw - busiestKw) / (live - 1);
      return {...m, itKw, meanKw, busiestKw, otherKw, marginKw:ratingKw - busiestKw,
        crossoverPct:100 * (ratingKw / meanKw - 1)};
    })};
  }
  const api={cooling,bounds,rayHit,rd115Sharing};
  if(typeof module==='object' && module.exports)module.exports=api;
  else root.TwinModel=api;
})(globalThis);
