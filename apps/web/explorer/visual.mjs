export function surface(canvas){
  const w=canvas.width=Math.max(1,canvas.clientWidth*2),h=canvas.height=canvas.clientHeight*2
  return [canvas.getContext('2d'),w,h]
}

export function strip(canvas,values,color,beats=[],duration=1){
  const [g,w,h]=surface(canvas)
  g.fillStyle=color
  for(let x=0;x<w;x+=7){
    const slice=values.slice(Math.floor(x/w*values.length),Math.ceil((x+7)/w*values.length))
    const rms=Math.sqrt(slice.reduce((sum,v)=>sum+v*v,0)/Math.max(slice.length,1))
    const a=Math.min(1,Math.max(.025,rms))**.85*h*.93
    g.fillRect(x,(h-a)/2,4,a)
  }
  g.fillStyle='#ffffff77'
  for(const [i,beat] of beats.entries())if(i%4===0)g.fillRect(beat/duration*w,0,1.5,h*.1)
}

export function landscape(canvas,report,t,energy={bass:0,voice:0,drum:0}){
  const [g,w,h]=surface(canvas)
  const rows=report.analysis.spectrum_db
  const hue=parseInt(report.sha256.slice(0,2),16)%80+172
  const gradient=g.createLinearGradient(0,0,w,h)
  gradient.addColorStop(0,'#16152b');gradient.addColorStop(1,'#352153')
  g.fillStyle=gradient;g.fillRect(0,0,w,h)
  const live=rows[Math.min(rows.length-1,Math.floor(t*10))]
  for(let layer=0;layer<48;layer++){
    const z=layer/48
    const row=rows[Math.floor(z*rows.length)]
    g.beginPath()
    for(let i=0;i<=150;i++){
      const x=i/150,index=Math.floor(x*63)
      const amp=Math.max(0,1+(row[index]*.7+live[index]*.3)/100)
      const hill=Math.exp(-((x-.58-.16*Math.sin(z*5+t*.26))**2)*15)
      const ridge=hill*(.17+.28*amp+.2*energy.bass)+.08*Math.sin(x*11+z*6+t*.6)+(.018+.055*energy.voice)*Math.sin(x*27-z*13+t*3)
      const y=h*(.54+z*.71-ridge)
      if(!i)g.moveTo(0,y);else g.lineTo(x*w,y)
    }
    g.lineTo(w,h*2);g.lineTo(0,h*2);g.closePath()
    g.fillStyle='hsl('+(hue+z*100)+' 48% '+(16+z*6)+'%)';g.fill()
    g.lineWidth=2.4;g.strokeStyle='hsl('+(hue+z*128)+' 90% '+(80-z*20)+'%)';g.stroke()
  }
  g.fillStyle='#ffdfad'
  for(let i=0;i<energy.drum*110;i++){
    const x=((i*137.51)%100)/100
    const y=.58-((t*.7+i*.137)%1)*.53
    g.beginPath();g.arc(x*w,y*h,1+i%4,0,Math.PI*2);g.fill()
  }
}

export function spectrum(canvas,rows){
  const [g,w,h]=surface(canvas)
  const step=Math.max(1,Math.floor(rows.length/w))
  for(let i=0;i<rows.length;i+=step)rows[i].forEach((db,j)=>{
    g.fillStyle='hsl('+(268+j*1.8)+' 85% '+Math.max(4,Math.min(85,90+db))+'%)'
    g.fillRect(i*w/rows.length,h-(j+1)*h/64,Math.ceil(step*w/rows.length),Math.ceil(h/64))
  })
}