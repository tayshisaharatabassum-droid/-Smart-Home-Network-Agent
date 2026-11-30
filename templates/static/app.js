async function refresh(){
  try{
    const res=await fetch('/api/state');const s=await res.json();
    document.getElementById('temp').textContent=Number(s.temperature).toFixed(1);
    document.getElementById('humidity').textContent=Number(s.humidity).toFixed(1);
    ['fan','dehumidifier'].forEach(id=>{const el=document.getElementById(id);el.textContent=s[id];el.className='value status '+(s[id]==='ON'?'on':'off')});
    document.getElementById('agentText').textContent=s.agent_enabled?'Agent is monitoring sensor data and making decisions automatically.':'Agent is paused. Sensors continue sending UDP data.';
    document.getElementById('toggle').textContent=s.agent_enabled?'Pause Agent':'Resume Agent';
    document.getElementById('sensorSource').textContent=s.last_sensor;
    const history=s.history||[];const chart=document.getElementById('chart');chart.innerHTML='';
    history.slice(-20).forEach(r=>{const t=document.createElement('div');t.className='bar';t.title=`${r.time} · ${r.temperature}°C`;t.style.height=Math.max(8,((r.temperature-15)/22)*100)+'%';chart.appendChild(t);const h=document.createElement('div');h.className='bar hum';h.title=`${r.time} · ${r.humidity}% humidity`;h.style.height=Math.max(8,(r.humidity/100)*100)+'%';chart.appendChild(h)});
    const logs=document.getElementById('logs');logs.innerHTML='';(s.logs||[]).slice(0,30).forEach(l=>{const row=document.createElement('div');row.className='log';const time=document.createElement('time');time.textContent=l.time;const msg=document.createElement('span');msg.textContent=l.message;row.append(time,msg);logs.appendChild(row)});
  }catch(e){console.error(e)}
}
async function toggleAgent(){await fetch('/api/agent/toggle',{method:'POST'});refresh()}
refresh();setInterval(refresh,1500);
