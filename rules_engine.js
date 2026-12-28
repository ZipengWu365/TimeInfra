'use strict'
// Every finding describes a declaration. Missing evidence must never become a pass.
function evaluateDesign(x) {
  const findings=[]
  function check(id, scope, invalid, missing, repair) {
    if (!scope) return
    const state=invalid?'conflict':missing?'unspecified':'aligned'
    findings.push({id,state,repair})
  }
  const predictive=['bike','energy','intra','stream'].includes(x.goal)
  const known=k=>x[k]!=null && x[k]!=='' && x[k]!=='unspecified'
  const after=(a,b)=>Date.parse(a)>Date.parse(b)
  const timed=known('available_at') || known('origin_t')
  const validTime=t=>typeof t==='string' && /(?:Z|[+-]\d\d:\d\d)$/.test(t) && Number.isFinite(Date.parse(t))
  check('Causal filtering',predictive,x.smoothing==='global',!known('smoothing'),
    'Fit filters on past data only, or use a filter that only looks back. Keep STL on the full series for studying the past.')
  check('Information at the cutoff',predictive,x.weather==='observed' || (timed && after(x.available_at,x.origin_t)) || (known('split') && x.split!=='rolling'),
    !known('weather') || !known('split') || (timed && !(validTime(x.origin_t)&&validTime(x.available_at))),
    'Split the data by time. Replace measured weather with calendar fields or a weather forecast issued before the start. Check both timestamps.')
  check('Target components',x.goal==='bike',x.components==='same',!known('components'),
    'Remove the casual and registered counts for the same hour. They add up to the total (cnt). Use only earlier values that were already published.')
  check('Training-only preprocessing',x.goal!=='signal',x.fit==='full',!known('fit'),
    'Fit scaling, gap filling, bins and feature selection on each training fold only. Converting between fixed units is safe.')
  for(const [id,goal,group] of [['Subject split required','har','subject'],['Patient split required','patient','patient']]){
    check(id,x.goal===goal,(known('split')&&x.split!==group)||x.overlap==='yes',
      !known('split')||!known('overlap'),
      'Split by '+group+'_id before making windows. Check that nobody appears on both sides.'+(goal==='patient'?' For PTB-XL check strat_fold 1–8 / 9 / 10.':''))
  }
  check('Channel and time axes',true,['reshape','mixed'].includes(x.axes),!known('axes'),
    'Convert NCL to NLC with y = np.swapaxes(x, 1, 2). Verify np.testing.assert_equal(y.swapaxes(1, 2), x).')
  check('Comparable protocols',true,x.protocol==='merge',!known('protocol') || (x.protocol==='aligned' && x.coverage!=='complete'),
    'Report scores separately when the test settings differ. Combine them only if the horizon, start dates, targets, fitting rules, metric and scaling all match.')
  const missing=x.coverage==='partial'
  check('Missing results',true,missing && ['silent','fill'].includes(x.policy),
    !known('coverage') || (missing && !known('policy')),
    'Don’t average the scores while tasks are missing. Report how many results you expected, how many you have and how many you filled in. Show how much the filling changes the score.')
  return findings
}
function sensitivity(){
  const a=[0.5,null], b=[0.6,0.6]
  const skill=v=>+(100*(1-Math.exp(v.reduce((s,n)=>s+Math.log(n),0)/v.length))).toFixed(2)
  return {example:'Synthetic only',expected:4,observed:3,
    common:[skill([a[0]]),skill([b[0]])],commonTasks:1,
    filled:[skill([a[0],1]),skill(b)],substitutions:1}
}
if(typeof module!=='undefined') module.exports={evaluateDesign,sensitivity}

