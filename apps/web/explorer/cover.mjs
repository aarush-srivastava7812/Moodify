// Original, deterministic landscape prints for the music library.
const palettes=[
 ['#251939','#8e446c','#f98066','#ffc877','#20183e','#432b58'],
 ['#152c3f','#22899e','#79d1be','#ffeeac','#112544','#22516b'],
 ['#391b46','#944997','#f691c2','#fff2ac','#2b1a4d','#67306a'],
 ['#182952','#4969c3','#aabbff','#ffe7ac','#121946','#293b82'],
 ['#43232f','#c34738','#ffad50','#fff3ae','#311631','#83363c'],
 ['#142b34','#38875e','#cad76d','#fff3bd','#082634','#2a5653']
]
export function artwork(id,large=false){
  const fixed=['fishin','USUAN1400037','USUAN1100768','USUAN1400011','USUAN1400049','vibe']
  const seed=[...id].reduce((h,c)=>(h*31+c.charCodeAt(0))>>>0,7)
  let state=seed
  const rnd=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296)
  const idx=fixed.includes(id)?fixed.indexOf(id):seed%6
  const [night,dusk,sky,sun,ink,hill]=palettes[idx]
  const uid=(large?'hero':'thumb')+seed
  const cx=695+(seed%60),cy=132
  let paths=''
  for(let i=0;i<6;i++){
    const y=124+i*13
    let d='M0 260'
    for(let x=0;x<=1020;x+=12){
      const height=y+Math.sin(x/55+i+seed)*24+Math.sin(x/25+i)*7+rnd()*9+Math.max(0,100-Math.abs(x-cx))*.46
      d+=' L'+x+' '+Math.round(height)
    }
    paths+='<path d="'+d+' V260Z" fill="'+(i<4?hill:ink)+'" opacity="'+(.18+i*.125)+'"/>'
  }
  paths+='<path fill="url(#sea'+uid+')" d="M0 206h1000v160H0z"/>'
  for(let i=0;i<(large?410:46);i++){
    const x=rnd()*1000,y=206+rnd()*153
    paths+='<rect x="'+x+'" y="'+y+'" width="'+(3+rnd()*47)+'" height="'+(1+rnd()*2)+'" opacity="'+(.08+rnd()*.27)+'" fill="'+(Math.abs(x-cx)<rnd()*110?sun:ink)+'"/>'
  }
  for(let i=0;i<35;i++){
    const y=207+i*3
    paths+='<rect x="'+(cx-32+rnd()*40)+'" y="'+y+'" width="'+(rnd()*65+9)+'" height="2" fill="'+sun+'" opacity=".52"/>'
  }
  for(let i=0;i<7;i++){
    paths+='<path transform="translate('+(cx-155+rnd()*285)+' '+(27+rnd()*80)+') scale('+(rnd()*.65+.35)+')" fill="'+ink+'" d="M-19 -5 Q-5 -5 0 0 Q5 -7 19 -10 Q6 -5 0 5 Q-5 -1 -19 -5"/>'
  }
  if(idx===0||idx===1)paths+='<g transform="translate(820 224)" fill="'+ink+'"><path d="M-39 0h77l-10 9h-57zM0-84v79h-33zM4-68l28 62H4z"/><path fill="'+sun+'" d="M-4-67v58h-23z"/><path opacity=".5" d="M-28 14h58l-19 4h-24zM-12 22H8l-5 3h-9z"/></g>'
  for(let i=0;i<(large?42:14);i++){
    const x=935+rnd()*100,y=235+rnd()*35,h=rnd()*140+20
    paths+='<path d="M'+x+' '+(y-h)+'l-16 '+h+'h32z" fill="'+ink+'"/>'
  }
  return '<svg viewBox="'+(large?'0 0 1000 360':'530 0 360 360')+'" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="'+uid+'" x2="0" y2="1"><stop stop-color="'+night+'"/><stop offset=".27" stop-color="'+dusk+'"/><stop offset=".57" stop-color="'+sky+'"/></linearGradient><linearGradient id="sea'+uid+'" x2="0" y2="1"><stop stop-color="'+sky+'"/><stop offset=".68" stop-color="'+hill+'"/><stop offset="1" stop-color="'+ink+'"/></linearGradient></defs><rect width="1000" height="360" fill="url(#'+uid+')"/><circle cx="'+cx+'" cy="'+cy+'" r="76" fill="'+sun+'"/>'+paths+'</svg>'
}
