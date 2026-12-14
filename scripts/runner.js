// runner.js: the ChatGPT image queue. Paste this whole file into the ChatGPT tab with the javascript tool AFTER the queue
// (art-src/ksq.js, written by prompts.py, sets window.ksQ = [[prompt, 'px-01-plate-bricks.png'], ...]), then call ksStart():
//   1. paste art-src/ksq.js   2. paste this file   3. await ksStart()
// It sends a prompt, waits until the new image has stopped changing, saves it to ~/Downloads under its name and sends the
// next. Poll with:  JSON.stringify({log: ksLog.slice(-6), i: ksState.i, n: ksQ.length})
// Never reload the tab while it runs (the queue lives in the page). One image takes about 2.5 minutes. More prompts can be
// pushed onto ksQ at any time:  ksQ.push([prompt, 'px-14-cut-x.png'])  (or ksAdd(prompt, name)).
// Chrome must allow multiple downloads from chatgpt.com.
//
// Slow page: if nothing new has appeared 10 minutes after a prompt (ksWait), it is sent once more, and after another 10
// minutes the item is logged SKIP and the queue goes on. A SKIP usually means the page was slow, not that the prompt failed:
// the image may well be in the chat by now. Recover it with  ksRecover()  (below) instead of making it again.
// Image limit: if ChatGPT's image limit is hit it PAUSES (log 'PAUSED limit at N') instead of skipping. To resume after a
// reload (for example after a plan upgrade): first localStorage.setItem('ksQrest', JSON.stringify(ksQ.slice(ksState.i)));
// reload, set window.ksQ = JSON.parse(localStorage.getItem('ksQrest')), paste this file again, then ksStart().
// A refused prompt (ChatGPT answers in words): reword it in place with  ksQ[ksState.i][0] = '...'; ksResend()  or drop it
// with  ksSkipNow().
window.ksWait = window.ksWait || 600000;
window.ksImgs=()=>[...document.querySelectorAll('img')].filter(i=>i.naturalWidth>900);
window.ksSave=async(src,name)=>{const b=await(await fetch(src)).blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove();return b.size;};
window.ksSend=async(text)=>{const el=document.querySelector('div.ProseMirror[contenteditable="true"]');if(!el)return 'no box';el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,text);await new Promise(r=>setTimeout(r,900));const b=[...document.querySelectorAll('button')].find(b=>/send/i.test((b.getAttribute('aria-label')||'')+(b.dataset.testid||'')) && b.offsetParent!==null);if(!b)return 'no send';b.click();return 'sent';};
window.ksSeen=new Set(ksImgs().map(i=>i.src));
window.ksLog=[];
window.ksState={i:0,prev:'',same:0,sentAt:0,resends:0,busy:false,done:[],skipped:[]};
window.ksMsgs0=document.querySelectorAll('[data-message-author-role="assistant"]').length;
window.ksLimited=()=>{const m=[...document.querySelectorAll('[data-message-author-role="assistant"]')];if(m.length<=ksMsgs0)return false;const t=(m[m.length-1].innerText||'');return /not enough usage|out of images|image creations for now|limit/i.test(t)&&!ksImgs().some(i=>!ksSeen.has(i.src));};
window.ksAdd=(prompt,name)=>{ksQ.push([prompt,name]);return ksQ.length;};
window.ksResend=async()=>{const r=await ksSend(ksQ[ksState.i][0]);ksState.sentAt=Date.now();ksLog.push('resend '+ksState.i+' '+r);return r;};
window.ksSkipNow=async()=>{const S=ksState;ksLog.push('SKIP '+ksQ[S.i][1]);S.skipped.push(ksQ[S.i][1]);S.i++;S.resends=0;if(S.i<ksQ.length){const r=await ksSend(ksQ[S.i][0]);S.sentAt=Date.now();ksLog.push('sent '+S.i+' '+r);}};
window.ksTick=async()=>{const S=ksState;if(S.busy)return;S.busy=true;try{
 if(S.i>=ksQ.length){clearInterval(window.ksTimer);ksLog.push('ALL DONE');return;}
 const stop=[...document.querySelectorAll('[data-testid="stop-button"]')].some(b=>b.offsetParent!==null);
 if(!stop&&ksLimited()){clearInterval(window.ksTimer);ksLog.push('PAUSED limit at '+S.i);return;}
 const nw=ksImgs().filter(i=>!ksSeen.has(i.src)&&i.offsetParent!==null);const last=nw[nw.length-1];
 if(last&&!stop&&last.complete){if(last.src===S.prev){S.same++;}else{S.prev=last.src;S.same=0;}}
 if(S.same>=3){const name=ksQ[S.i][1];const sz=await ksSave(S.prev,name);ksImgs().forEach(i=>ksSeen.add(i.src));window.ksMsgs0=document.querySelectorAll('[data-message-author-role="assistant"]').length;S.done.push(name);ksLog.push('saved '+name+' '+sz);S.i++;S.prev='';S.same=0;S.resends=0;
   if(S.i<ksQ.length){await new Promise(r=>setTimeout(r,2500));const r=await ksSend(ksQ[S.i][0]);S.sentAt=Date.now();ksLog.push('sent '+S.i+' '+r);}return;}
 if(!stop&&!last&&S.sentAt&&Date.now()-S.sentAt>ksWait&&S.resends<1){await ksResend();S.resends++;}
 else if(!stop&&!last&&S.sentAt&&Date.now()-S.sentAt>ksWait&&S.resends>=1){await ksSkipNow();}
}finally{S.busy=false;}};
window.ksStart=async()=>{const r=await ksSend(ksQ[0][0]);ksState.sentAt=Date.now();ksLog.push('sent 0 '+r);clearInterval(window.ksTimer);window.ksTimer=setInterval(ksTick,3000);return r;};
// Recovery (written from the notes of a run where the page was slow; read the log first). Every image ChatGPT made in this
// chat, in the order it was made, taken from the chat's scroll container:
window.ksChat=()=>{const root=document.querySelector('.thread-scroll-container')||document;const seen=new Set();return [...root.querySelectorAll('img')].filter(i=>i.naturalWidth>900&&!seen.has(i.src)&&seen.add(i.src));};
// ksRecover(first): the n-th picture of the chat belongs to the n-th prompt sent in it, so every SKIPped name is saved from
// its place. `first` = the index in ksQ of the first prompt sent in THIS chat (0 for the first chat). Look at the saved
// pictures afterwards (sheet.py): if a refused prompt shifted the order, the names are wrong and the item must be redone.
window.ksRecover=async(first=0)=>{const imgs=ksChat();const out=[];for(const name of ksState.skipped){const k=ksQ.findIndex(q=>q[1]===name)-first;if(k>=0&&imgs[k]){const sz=await ksSave(imgs[k].src,name);ksState.done.push(name);out.push(name+' '+sz);}else out.push(name+' NOT FOUND (chat has '+imgs.length+' images)');}ksLog.push('recovered '+out.length);return out;};
'ready '+(window.ksQ?ksQ.length:'NO QUEUE: paste ksq.js first');
