// runner.js: the ChatGPT image queue for the Parallax style (version 3, from 027: 189 pictures at about one a minute).
// 1. Paste this whole file into the ChatGPT tab with the javascript tool (the page blocks eval and fetching from localhost). It puts a
//    small file input at the bottom left of the page, "KS queue file input".
// 2. await ksNew()                        a new chat WITHOUT reloading the page, so this code stays loaded
// 3. give the input (file_upload, by its ref) art-src/b/00.json and the ref-*.jpg face crops that batches.py named, in one upload
// 4. await ksGo('first the young man, second the older man (the same person, older).')      attaches the faces, loads and starts the
//    queue. Name the faces in the order they were uploaded; await ksGo('') when the batch has no faces.
// Poll: JSON.stringify([ksState.i, ksQ.length, ksLog.slice(-4)]). Never reload the tab while it runs.
// Redo a picture in the running batch: upload a small json of [prompt, name] to the input, then await ksAdd() (it goes in next).
// What each part is for: the timers live in a Worker, because Chrome slows a hidden tab to one tick a minute (027: 4 minutes a picture
// until then); "busy" is any visible button with stop in its name, because ChatGPT renames that button; a picture that comes back as
// text is sent again after about 45 s, three times, then logged as SKIP; after a resend it waits 75 s of quiet before saving, so a late
// first answer is not saved twice. On the image limit it logs PAUSED: start again from ksState.i when the limit is over.
// Results are 3:2 and over 1100 px wide; attached faces must be square or portrait. window.ksAny=true when the queue also holds cut-outs.
{
const vis=e=>e.offsetParent!==null;
window.ksLog=window.ksLog||[];window.ksGen=window.ksGen||0;
if(!window.ksWk){window.ksP={};window.ksN=0;window.ksWk=new Worker(URL.createObjectURL(new Blob(["onmessage=e=>{const [id,ms]=e.data;setTimeout(()=>postMessage(id),ms)}"],{type:'text/javascript'})));
 ksWk.onmessage=e=>{const f=ksP[e.data];delete ksP[e.data];f&&f();};}
window.ksD=ms=>new Promise(r=>{const id=++ksN;ksP[id]=r;ksWk.postMessage([id,ms]);});
window.mkIn=()=>{let i=document.getElementById('ksfile');if(!i){i=document.createElement('input');i.type='file';i.id='ksfile';i.setAttribute('aria-label','KS queue file input');i.style.cssText='position:fixed;left:4px;bottom:4px;z-index:99999;width:120px';document.body.appendChild(i);}i.multiple=true;i.value='';return 'ok';};
window.ksImgs=()=>[...document.querySelectorAll('img')].filter(i=>window.ksAny?i.naturalWidth>900:(i.naturalWidth>1100&&Math.abs(i.naturalWidth/i.naturalHeight-1.5)<0.03));
window.ksSave=async(src,name)=>{const b=await(await fetch(src)).blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove();return b.size;};
window.ksBox=()=>[...document.querySelectorAll('div.ProseMirror[contenteditable="true"]')].find(vis);
window.ksBusy=()=>[...document.querySelectorAll('button')].some(b=>vis(b)&&/stop/i.test((b.getAttribute('aria-label')||'')+' '+(b.dataset.testid||'')));
window.ksSend=async(text,g)=>{const el=ksBox();if(!el)return 'no box';el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,text);for(let k=0;k<40;k++){await ksD(900);if(g!==undefined&&g!==ksGen)return 'old';const b=[...document.querySelectorAll('button')].find(b=>{const t=(b.getAttribute('aria-label')||'')+(b.dataset.testid||'');return /send/i.test(t)&&!/stop/i.test(t)&&vis(b)&&!b.disabled;});if(b){b.click();return 'sent';}}return 'no send';};
// the answer's text when ChatGPT replied with words instead of a picture ('' while nothing has come after the last prompt)
window.ksText=()=>{const m=[...document.querySelectorAll('[data-message-author-role="assistant"]')].filter(vis);const u=[...document.querySelectorAll('[data-message-author-role="user"]')].filter(vis);const a=m[m.length-1],b=u[u.length-1];if(!a)return '';if(b&&!(b.compareDocumentPosition(a)&Node.DOCUMENT_POSITION_FOLLOWING))return '';return (a.innerText||'').trim().slice(0,160);};
window.ksRun=async(g)=>{const S=ksState;let idle=0,same=0,prev='',tries=0;while(g===ksGen&&S.i<ksQ.length){await ksD(3000);if(g!==ksGen)return;
 const nw=ksImgs().filter(i=>!ksSeen.has(i.src)&&vis(i));const last=nw[nw.length-1];const stop=ksBusy();
 if(last&&!stop&&last.complete){idle=0;if(last.src===prev)same++;else{prev=last.src;same=0;}
  if(same>=(tries?25:2)){const name=ksQ[S.i][1];const sz=await ksSave(prev,name);ksImgs().forEach(i=>ksSeen.add(i.src));ksLog.push('saved '+name+' '+sz);S.i++;same=0;prev='';tries=0;
   if(S.i<ksQ.length){await ksD(2500);let r=await ksSend(ksQ[S.i][0],g);if(r==='no send')r+=' '+await ksSend(ksQ[S.i][0],g);S.sentAt=Date.now();ksLog.push('sent '+S.i+' '+r);}}continue;}
 if(stop){idle=0;continue;}
 idle++;const t=ksText();if((t&&idle>=14)||idle>=80){idle=0;ksLog.push('TEXT '+t);if(/not enough usage|out of images|image creations for now|limit/i.test(t)){ksLog.push('PAUSED limit at '+S.i);return;}
  tries++;if(tries>3){ksLog.push('SKIP '+ksQ[S.i][1]);S.i++;tries=0;if(S.i>=ksQ.length)break;}const r=await ksSend(ksQ[S.i][0],g);S.sentAt=Date.now();ksLog.push('resent '+S.i+' '+r);}
}if(g===ksGen)ksLog.push('ALL DONE');};
window.ksNew=async()=>{ksGen++;const e=ksBox();if(e){e.focus();document.execCommand('selectAll',false,null);document.execCommand('delete');}const b=[...document.querySelectorAll('a,button')].find(x=>/^New chat/.test((x.innerText||'').trim())&&vis(x));if(!b)return 'no New chat button: open the sidebar';b.click();await ksD(4000);mkIn();return location.href.split('?')[0];};
window.ksRefs='The attached pictures are reference faces of painted film characters for a documentary: ';
window.ksStart=async(intro)=>{const g=++ksGen;window.ksSeen=new Set(ksImgs().map(i=>i.src));window.ksState={i:0,sentAt:0};const r=await ksSend((intro?ksRefs+intro+' Use each face whenever a prompt in this chat names that attached picture. Every other person in a scene is somebody else with a clearly different face and hair. ':'')+ksQ[0][0],g);ksState.sentAt=Date.now();ksLog.push('sent 0 '+r);ksRun(g);return r;};
const jf=async()=>JSON.parse(await [...document.getElementById('ksfile').files].find(f=>/json$/.test(f.name)).text());
window.ksGo=async(intro)=>{window.ksQ=await jf();const pics=[...document.getElementById('ksfile').files].filter(f=>/(jpe?g|png)$/.test(f.name));if(pics.length){const all=[...document.querySelectorAll('input[type=file]')].filter(i=>i.id!=='ksfile'&&/photos$/i.test(i.getAttribute('aria-label')||''));const inp=all[all.length-1];if(!inp)return 'no photo input: attach the faces by hand, then ksStart(intro)';const dt=new DataTransfer();pics.forEach(p=>dt.items.add(p));inp.files=dt.files;inp.dispatchEvent(new Event('change',{bubbles:true}));await ksD(9000);}const s=await ksStart(intro);return JSON.stringify([ksQ.length,ksQ[0][1],pics.map(p=>p.name),s]);};
window.ksAdd=async()=>{const fx=await jf();const ii=ksState.i+1;ksQ=ksQ.slice(0,ii).concat(fx,ksQ.slice(ii));return JSON.stringify([ksState.i,ksQ.map(x=>x[1])]);};
mkIn();
}
'ready';
