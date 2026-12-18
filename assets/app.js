// reveal on scroll
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
// stage timeline
document.querySelectorAll('[data-stages]').forEach(w=>{
  const bs=w.querySelectorAll('.stage-btn'),ps=w.querySelectorAll('.stage-panel');
  bs.forEach((b,i)=>b.addEventListener('click',()=>{bs.forEach(x=>x.setAttribute('aria-selected','false'));ps.forEach(p=>p.classList.remove('on'));b.setAttribute('aria-selected','true');ps[i].classList.add('on')}));
});
// quiz
document.querySelectorAll('[data-quiz]').forEach(qz=>{
  const qs=[...qz.querySelectorAll('.q')],bar=qz.querySelector('.qbar i');let i=0,score=0;
  const show=()=>{qs.forEach((q,k)=>q.classList.toggle('on',k===i));bar.style.width=(i/qs.length*100)+'%'};
  qz.querySelectorAll('.qopt').forEach(o=>o.addEventListener('click',()=>{score+=+o.dataset.s;i++;
    if(i<qs.length)return show();
    qs.forEach(q=>q.classList.remove('on'));bar.style.width='100%';
    const r=score>=2?'keep':score<=-2?'sell':'talk';qz.querySelector('.qres[data-r="'+r+'"]').classList.add('on')}));
  qz.querySelectorAll('.qback').forEach(b=>b.addEventListener('click',()=>{i=0;score=0;qz.querySelectorAll('.qres').forEach(r=>r.classList.remove('on'));show()}));
  show();
});
// video placeholders: swap in real embed by setting data-embed="https://www.youtube.com/embed/ID"
document.querySelectorAll('.video[data-embed]').forEach(v=>v.addEventListener('click',()=>{
  if(!v.dataset.embed)return;
  v.outerHTML='<iframe style="width:100%;aspect-ratio:16/9;border:0;border-radius:22px" src="'+v.dataset.embed+'?autoplay=1" allow="autoplay;encrypted-media" allowfullscreen></iframe>'}));
// storybook journey: draw a path through the markers, walk a figure along it as you scroll
document.querySelectorAll('.journey').forEach(J=>{
  const svg=J.querySelector('.jsvg'),base=svg.querySelector('.jpath'),done=svg.querySelector('.jdone'),
        fig=J.querySelector('.walker-fig'),sun=J.querySelector('.jsun'),marks=[...J.querySelectorAll('.jmark')];
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;let len=0,ys=[];
  function build(){
    const r=J.getBoundingClientRect();
    const pts=marks.map(m=>{const b=m.getBoundingClientRect();return[b.left-r.left+b.width/2,b.top-r.top+b.height/2]});
    let d=`M${pts[0][0]} ${pts[0][1]}`;
    const bw=r.width<700?18:Math.min(260,r.width*.26);for(let i=1;i<pts.length;i++){const[a,b]=pts[i-1],[c,e]=pts[i],my=(e-b)/2,k=(i%2?1:-1)*bw;d+=` C${a+k} ${b+my*.6} ${c+k} ${e-my*.6} ${c} ${e}`}
    base.setAttribute('d',d);done.setAttribute('d',d);len=done.getTotalLength();
    done.style.strokeDasharray=len;ys=pts.map(p=>p[1]);update();
  }
  function update(){
    const r=J.getBoundingClientRect(),vh=innerHeight;
    let p=reduce?1:Math.min(1,Math.max(0,(vh*.6-r.top)/(r.height-vh*.25)));
    done.style.strokeDashoffset=len*(1-p);
    const pt=done.getPointAtLength(len*p);fig.style.transform=`translate(${pt.x}px,${pt.y}px)`;
    marks.forEach((m,i)=>m.classList.toggle('lit',pt.y>=ys[i]-4));
    if(sun)sun.style.transform=`translateY(${(1-p)*160}px) rotate(${p*90}deg)`;
  }
  build();addEventListener('resize',build);addEventListener('scroll',update,{passive:true});
  document.fonts&&document.fonts.ready.then(build);
});
