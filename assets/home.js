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
