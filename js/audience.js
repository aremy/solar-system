// Mesure d'audience (Google Analytics 4), sur le modèle de aremy/deputies :
//   - rien n'est chargé ni déposé avant un accord explicite ; refuser est aussi simple qu'accepter ;
//   - le choix est redemandé après six mois et peut être retiré à tout moment.
(() => {
  // Identifiant du flux GA4 (« G-… »). Vide : aucune mesure, et aucun bandeau.
  const ID = 'G-VG0DMQCCRQ'
  // Ailleurs que sur le site publié, les événements restent dans window.dataLayer : rien ne part chez Google.
  const EN_LIGNE = location.hostname === 'aremy.github.io'
  const CLE = 'systeme-solaire-audience', SIX_MOIS = 182 * 864e5, TREIZE_MOIS = 395 * 86400

  const bandeau = document.querySelector('#cookies')
  const gerer = document.querySelector('#gerer-cookies')
  if (!ID) return

  function lire() {
    try { const c = JSON.parse(localStorage.getItem(CLE)); return c && Date.now() - c.date < SIX_MOIS ? c.choix : null } catch { return null }
  }
  let choix = lire()

  function gtag() { window.dataLayer.push(arguments) }
  const evenement = (nom, details = {}) => { if (choix === 'oui') gtag('event', nom, details) }

  let pret = false
  function demarrer() {
    window[`ga-disable-${ID}`] = false
    if (pret) return
    pret = true
    window.dataLayer = window.dataLayer || []
    let provenance = ''
    try { provenance = document.referrer ? new URL(document.referrer).origin + '/' : '' } catch { /* provenance illisible */ }
    gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' })
    // Avant 'js' : le script de Google démarre à cette commande, et ignore les réglages donnés ensuite.
    gtag('set', { page_location: location.origin + location.pathname + location.search, page_referrer: provenance, send_page_view: false, allow_google_signals: false, allow_ad_personalization_signals: false, cookie_expires: TREIZE_MOIS, cookie_update: false, cookie_path: location.pathname })
    gtag('js', new Date())
    gtag('config', ID)
    gtag('event', 'page_view')
    if (!EN_LIGNE) return
    const s = document.createElement('script')
    s.async = true
    s.src = `https://www.googletagmanager.com/gtag/js?id=${ID}`
    document.head.append(s)
  }

  function arreter() {
    window[`ga-disable-${ID}`] = true
    for (const c of document.cookie.split('; ')) {
      const n = c.split('=')[0]
      if (/^_ga/.test(n)) for (const d of ['', `;domain=${location.hostname}`]) for (const p of ['/', location.pathname]) document.cookie = `${n}=;max-age=0;path=${p}${d}`
    }
  }

  function choisir(reponse) {
    choix = reponse
    try { localStorage.setItem(CLE, JSON.stringify({ choix, date: Date.now() })) } catch { /* navigation privée : le choix vaut pour cette visite */ }
    bandeau.hidden = true
    if (choix === 'oui') { demarrer(); observer() } else arreter()
  }

  // Chapitre vu : il occupe le milieu de l'écran pendant cinq secondes. Compté une fois par visite.
  const chapitres = [...document.querySelectorAll('.book-section[id]')]
  const vus = new Set(), minuteurs = new Map()
  const observateur = new IntersectionObserver((entrees) => {
    for (const { target, isIntersecting } of entrees) {
      clearInterval(minuteurs.get(target))
      if (!isIntersecting || vus.has(target.id)) continue
      minuteurs.set(target, setInterval(() => {
        if (document.hidden || choix !== 'oui') return
        clearInterval(minuteurs.get(target))
        vus.add(target.id)
        evenement('chapter_viewed', { chapter: target.id })
        if (vus.size === Math.ceil(chapitres.length * 0.8)) evenement('reading_completed')
      }, 5000))
    }
  }, { rootMargin: '-50% 0px -50% 0px' })
  const observer = () => chapitres.forEach((c) => observateur.observe(c))

  // En premier (capture) : le clic est caché aux « mesures améliorées » de Google, qui le compteraient en double.
  document.addEventListener('click', (e) => {
    const a = e.target.closest?.('a[href]')
    if (choix !== 'oui' || !a) return
    if (a.closest('.contents')) evenement('contents_used', { chapter: a.hash.slice(1) })
    else if (a.hostname !== location.hostname) {
      e.stopImmediatePropagation()
      evenement('external_link_opened', { external_site: a.hostname })
    }
  }, true)
  addEventListener('beforeprint', () => evenement('print_opened'))

  bandeau.querySelector('[data-choix="non"]').addEventListener('click', () => choisir('non'))
  bandeau.querySelector('[data-choix="oui"]').addEventListener('click', () => choisir('oui'))
  gerer.addEventListener('click', () => { bandeau.hidden = false; bandeau.querySelector('button').focus() })
  gerer.hidden = false

  if (choix === 'oui') { demarrer(); observer() }
  bandeau.hidden = !!choix
})()
