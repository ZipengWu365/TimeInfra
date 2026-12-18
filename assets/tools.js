'use strict'

// All task tables are plain HTML. Links still work with JavaScript turned off.
const panels = Array.from(document.querySelectorAll('.panel'))
const taskLinks = document.querySelectorAll('.tasks a')
const picker = document.querySelector('.mobile-task select')
const field = document.querySelector('.search input')
const rows = document.querySelectorAll('#index li')
const reset = document.getElementById('clear')
const heading = document.querySelector('#all h2')
const count = document.getElementById('count')
const empty = document.getElementById('empty')

function normalise(term) {
  return term.toLowerCase().replace(/[-_–]+/g, ' ').trim()
}

function showGuide() {
  const fragment = location.hash.substring(1)
  const query = new URLSearchParams(fragment).get('q')?.slice(0,100) || ''
  const target = query ? 'all' : fragment
  const current = panels.find(panel => panel.id === target) || panels[0]
  for (const panel of panels) panel.hidden = panel !== current
  for (const link of taskLinks) {
    if (link.hash === '#' + current.id) link.setAttribute('aria-current', 'location')
    else link.removeAttribute('aria-current')
  }
  picker.value = current.id
  if (field.value !== query) field.value = query
  if (current.id !== 'all') return

  const terms = normalise(query).split(/\s+/).filter(Boolean)
  let matches = 0
  for (const row of rows) {
    const fullText = normalise(row.dataset.terms)
    row.hidden = !terms.every(term => fullText.includes(term))
    if (!row.hidden) matches++
  }
  count.textContent = matches === 1 ? '1 tool' : matches + ' tools'
  heading.textContent = terms.length ? 'Search results' : 'All tools'
  empty.hidden = matches > 0
  reset.hidden = !query
}

// A query is a single history step. Back restores the preceding task.
function search() {
  const query = field.value
  const hash = query ? '#q=' + encodeURIComponent(query) : '#all'
  const action = location.hash.startsWith('#q=') ? 'replaceState' : 'pushState'
  history[action](null, '', hash)
  showGuide()
}

function navigate() {
  if (location.hash === '#results') return
  showGuide()
  window.scrollTo(0,0)
}
field.addEventListener('input', search)
reset.addEventListener('click', () => {
  field.value = ''
  search()
  field.focus()
})
picker.addEventListener('change', () => { location.hash = picker.value })
window.addEventListener('hashchange', navigate)
window.addEventListener('pageshow', showGuide)
document.querySelector('.search').hidden = false
document.querySelector('.mobile-task').hidden = false
document.querySelector('.skip').addEventListener('click', event => {
  event.preventDefault()
  const results = document.getElementById('results')
  results.focus({preventScroll:true})
  results.scrollIntoView()
})
document.documentElement.classList.add('enhanced')
navigate()
