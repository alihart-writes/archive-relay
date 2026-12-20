'use strict';
const $ = id => document.getElementById(id);
const state = { channels:[], index:0, items:[], live:false, request:0, mediaRequest:0, playing:null };
const enc = encodeURIComponent;
const type = v => typeof v === 'string';
function allowedLicense(v) {
  if (Array.isArray(v)) return v.some(allowedLicense);
  if (!type(v)) return false;
  return /^https?:\/\/creativecommons\.org\/(publicdomain\/|licenses\/by\/)/i.test(v);
}
const https = v => type(v) && v.startsWith('https://');
async function json(url) {
  const controller = new AbortController();
  const timeout = setTimeout(()=>controller.abort(),15000);
  try {
    const res = await fetch(url,{signal:controller.signal,cache:'no-store'});
    if(!res.ok) throw new Error('Request failed ('+res.status+')');
    return await res.json();
  } finally {clearTimeout(timeout);}
}
function validSchedule(data) {
  return (Array.isArray(data?.channels)?data.channels:[]).filter(ch=>type(ch?.name)&&Array.isArray(ch.programs)).map(ch=>({name:ch.name,programs:ch.programs.filter(p=>type(p?.title)&&https(p.url)&&Number.isFinite(p.start)&&Number.isFinite(p.end)&&p.end>p.start&&['mp4','hls','dash'].includes(p.format)).sort((a,b)=>a.start-b.start)})).filter(ch=>ch.programs.length);
}
function notice(s='') { $('notice').textContent=s; }
function renderChannels() {
  $('channels').replaceChildren();
  state.channels.forEach((ch,i)=>{
    const button=document.createElement('button');button.type='button';button.textContent=ch.name;
    button.setAttribute('aria-pressed',String(i===state.index));button.onclick=()=>selectChannel(i);
    $('channels').append(button);
  });
}
const now=()=>Math.floor(Date.now()/1000);
async function selectChannel(index) {
  state.index=index;const id=++state.request;state.items=[];$('search').value='';notice();renderChannels();renderPrograms();
  const ch=state.channels[index];if(!ch)return;
  $('channel-title').textContent=ch.name;$('count').textContent='Loading programs…';
  try {
    if(state.live) state.items=ch.programs.filter(p=>p.end>now());
    else {
      const url=new URL('https://archive.org/advancedsearch.php');
      url.searchParams.set('q','('+ch.query+') AND licenseurl:*');
      ['identifier','title','licenseurl','year'].forEach(f=>url.searchParams.append('fl[]',f));
      url.searchParams.set('sort[]','downloads desc');url.searchParams.set('rows','100');url.searchParams.set('page','1');url.searchParams.set('output','json');
      const data=await json(url.href);if(id!==state.request)return;
      if(!Array.isArray(data?.response?.docs))throw new Error('Unexpected response');
      state.items=data.response.docs.filter(d=>type(d.identifier)&&type(d.title)&&allowedLicense(d.licenseurl));
    }
    if(id!==state.request)return;renderPrograms();
  } catch(e) {
    if(id!==state.request)return;
    $('count').textContent='Could not load programs';notice('The provider may be temporarily unavailable or blocking browser requests. Try refreshing or choose another channel.');
  }
}
function renderPrograms() {
  const query=$('search').value.trim().toLowerCase();
  const items=state.items.filter(p=>p.title.toLowerCase().includes(query));
  $('programs').replaceChildren();$('count').textContent=items.length+' program'+(items.length===1?'':'s');
  for(const p of items){
    const button=document.createElement('button');button.className='program';button.type='button';
    const thumb=document.createElement('span');thumb.className='thumb';const fallback=document.createElement('span');fallback.textContent='▶';thumb.append(fallback);
    if(p.identifier){const img=document.createElement('img');img.alt='';img.loading='lazy';img.src='https://archive.org/services/img/'+enc(p.identifier);img.onerror=()=>img.remove();thumb.append(img);}
    const title=document.createElement('strong');title.textContent=p.title;
    const meta=document.createElement('small');meta.textContent=state.live?(p.start<=now()&&p.end>now()?'ON NOW':new Date(p.start*1000).toLocaleString()):(p.year?String(p.year):'Archive film');
    button.append(thumb,title,meta);button.onclick=()=>play(p);$('programs').append(button);
  }
}
async function play(p) {
  const id=++state.mediaRequest;notice();
  try {
    if(state.live){
      const t=now();if(t<p.start||t>=p.end){notice('This program is not on air now. Refresh for the current lineup.');return;}
      if(p.format!=='mp4'&&!(p.format==='hls'&&$('video').canPlayType('application/vnd.apple.mpegurl'))){notice('This stream format needs native playback support. Try the Roku app.');return;}
      startMedia(p.url,p.title,null,t-p.start,p);return;
    }
    $('details').textContent='Checking video files and license metadata…';
    const data=await json('https://archive.org/metadata/'+enc(p.identifier));if(id!==state.mediaRequest)return;
    if(!allowedLicense(data?.metadata?.licenseurl))throw new Error('License metadata is missing or outside the discovery filter.');
    const files=(Array.isArray(data.files)?data.files:[]).filter(f=>type(f.name)&&/\.mp4$/i.test(f.name)&&f.private!==true&&f.private!=='true'&&f.private!==1&&f.private!=='1');
    const best=files.find(f=>['h.264','512kb mpeg4'].includes(String(f.format).toLowerCase()))||files[0];
    if(!best)throw new Error('No downloadable MP4 listed for this item.');
    startMedia('https://archive.org/download/'+enc(p.identifier)+'/'+best.name.split('/').map(enc).join('/'),p.title,'https://archive.org/details/'+enc(p.identifier),0,null);
  }catch(e){if(id!==state.mediaRequest)return;$('details').textContent='Could not open this program.';notice(e.message||'Video unavailable.');}
}
function startMedia(url,title,source,offset,liveProgram){
  const video=$('video');state.playing=liveProgram;video.pause();video.hidden=false;$('placeholder').hidden=true;
  $('playing').textContent=title;$('details').textContent=liveProgram?'Live schedule playback':'Direct from Internet Archive';
  $('source').hidden=!source;if(source)$('source').href=source;
  video.onloadedmetadata=()=>{if(offset>0&&Number.isFinite(video.duration)){try{video.currentTime=Math.min(offset,Math.max(0,video.duration-1));}catch{notice('This stream does not support seeking.');}}};
  video.src=url;video.play().catch(()=>{ $('details').textContent='Press play to begin watching.'; });
}
$('video').addEventListener('error',()=>notice('Video unavailable or unsupported by this browser. Select another program or open the original item.'));
$('search').addEventListener('input',renderPrograms);
$('refresh').onclick=()=>init(state.index);
async function init(index=0){
  const token=++state.request;
  try{
    const config=await json('config/settings.json');if(token!==state.request)return;
    state.live=false;state.channels=(Array.isArray(config.channels)?config.channels:[]).filter(c=>type(c.name)&&type(c.query));
    if(https(config.scheduleUrl)){
      try{const feed=validSchedule(await json(config.scheduleUrl));if(token!==state.request)return;if(feed.length){state.channels=feed;state.live=true;}else notice('Schedule unavailable. Showing discovery channels.');}
      catch{if(token!==state.request)return;notice('Schedule unavailable. Showing discovery channels.');}
    }
    $('mode').textContent=state.live?'LIVE SCHEDULE · CONFIGURED PROVIDER':'INDEPENDENT ARCHIVE DISCOVERY';
    if(!state.channels.length)throw new Error('No channels configured.');
    selectChannel(Math.min(index,state.channels.length-1));
  }catch(e){if(token!==state.request)return;$('count').textContent='Cannot load channels';notice('Check that config/settings.json was uploaded with the website.');}
}
setInterval(()=>{
  if(state.playing&&now()>=state.playing.end){$('video').pause();state.playing=null;notice('This broadcast slot has ended. Refresh for the next program.');}
},5000);
init();
