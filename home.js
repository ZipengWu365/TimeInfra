'use strict'
const motion = document.querySelector('#motion source')
const pause = document.getElementById('pause')
const preference = matchMedia('(prefers-reduced-motion: reduce)')
let paused = preference.matches
function syncMotion() {
  motion.media = paused ? 'not all' : 'screen'
  const action = paused ? 'Play logo animation' : 'Pause logo animation'
  pause.title = action
  pause.setAttribute('aria-label', action)
  pause.querySelector('path').setAttribute('d', paused ? 'M5 3L12 8L5 13Z' : 'M5 3v10m6-10v10')
  pause.hidden = false
}
pause.addEventListener('click', () => { paused = !paused; syncMotion() })
preference.addEventListener('change', () => { paused = preference.matches; syncMotion() })
syncMotion()

if(location.hash==='#forecast')location.replace('explore.html#forecast')
document.querySelector('.finder').onsubmit=event=>{
  event.preventDefault()
  const term=document.getElementById('query').value.trim()
  const name=term.toLowerCase().replace(/[- &]+/g,' ')
  const shortcuts={anomaly:'anomaly-detection',impute:'imputation',energy:'energy',traffic:'traffic',finance:'finance',healthcare:'healthcare'}
  const signalRoutes={
    'fmri':'healthcare-fmri','functional mri':'healthcare-fmri','bold':'healthcare-fmri',
    'eeg':'healthcare-eeg','ecg':'healthcare-ecg','ekg':'healthcare-ecg',
    'sleep signals':'healthcare-sleep','sleep':'healthcare-sleep','sleep staging':'healthcare-sleep','psg':'healthcare-sleep',
    'polysomnography':'healthcare-sleep','sleep eeg':'healthcare-sleep',
    'semg':'wearables-semg','wrist emg':'wearables-semg','wrist semg':'wearables-semg',
    'emg':'wearables-semg','meta emg':'wearables-semg','meta wrist emg':'wearables-semg',
    'meta semg':'wearables-semg','surface emg':'wearables-semg','meta wristband':'wearables-semg',
    'hand gestures':'wearables-semg','gesture recognition':'wearables-semg','hand gesture recognition':'wearables-semg',
    'meta gestures':'wearables-semg','meta hand gestures':'wearables-semg','discrete gestures':'wearables-semg',
    'gestures':'wearables-semg','meta gesture recognition':'wearables-semg','finger gestures':'wearables-semg',
    'har':'wearables','human activity recognition':'wearables','imu':'wearables-imu','gyroscope':'wearables-imu',
    'accelerometer':'wearables-accelerometer','wrist acceleration':'wearables-accelerometer'
  }
  const signal=name.replace(/ (?:foundation )?models?$/,'')
  if(Object.hasOwn(signalRoutes,signal)){
    location.href='applications.html#'+signalRoutes[signal]
    return
  }
  const paths=Array.from(document.querySelectorAll('.path-card'))
  const target=paths.find(a=>a.hash.slice(1)===shortcuts[name] || a.querySelector('h3').textContent.toLowerCase().replace(/[- &]+/g,' ')===name)
  location.href=target?.href||'resources.html'+(term?'#q='+encodeURIComponent(term):'')
}

// Move the forecast start in the opening chart.
const strip=document.getElementById('strip'), cutoff=document.getElementById('cutoff')
const hours=192
function showCutoff(){
  const hour=Number(cutoff.value)
  const start=new Date(Date.UTC(2012,11,3,hour))
  const when=start.toLocaleString('en-GB',{timeZone:'UTC',weekday:'long',day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'})
  strip.style.setProperty('--cut',hour/hours*100+'%')
  cutoff.setAttribute('aria-valuetext',when+'. '+hour+' hours known, '+(hours-hour)+' to predict.')
}
function fitCutoff(){
  // On a narrow screen the first days are off to the left. Keep the line in view.
  const plot=cutoff.parentElement.getBoundingClientRect(), view=cutoff.closest('.strip-view').getBoundingClientRect()
  cutoff.min=Math.max(24,Math.ceil((view.left-plot.left)/plot.width*hours)+8)
  showCutoff()
}
// The native thumb travels less than the full width, so place the line from the pointer.
function dragCutoff(event){
  const plot=cutoff.parentElement.getBoundingClientRect()
  const hour=Math.round((event.clientX-plot.left)/plot.width*hours)
  cutoff.value=Math.min(cutoff.max,Math.max(cutoff.min,hour))
  showCutoff()
}
cutoff.hidden=false
cutoff.addEventListener('input',showCutoff)
cutoff.addEventListener('pointerdown',event=>{
  event.preventDefault()
  cutoff.focus({preventScroll:true})
  cutoff.setPointerCapture(event.pointerId)
  dragCutoff(event)
})
cutoff.addEventListener('pointermove',event=>{if(cutoff.hasPointerCapture(event.pointerId))dragCutoff(event)})
window.addEventListener('resize',fitCutoff)
fitCutoff()
