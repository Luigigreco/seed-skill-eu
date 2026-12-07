# Registro delle fonti pubbliche e gratuite

Fonti per trovare investitori, aziende e notizie su round seed in Europa. Il tool non usa fonti a
pagamento: una fonte dietro paywall o abbonamento ha stato `esclusa`. Verifica con curl il 2026-12-07,
user agent generico, dalla rete del sandbox. `verificata` vuol dire pagina scaricata (HTTP 200, o 3xx
verso 200) e contenuto che conferma l'accesso libero.

| cc | voce | stato | fonte https | paywall | note |
|---|---|---|---|---|---|
| it | Registro Imprese, ricerca imprese (InfoCamere) | verificata | https://www.registroimprese.it/ | parziale | HTTP 200; la pagina offre «Ricerca Imprese Gratuita»; visure e documenti ufficiali sono a pagamento; nessuna API pubblica gratuita vista; verifica 2026-12-07 |
| it | dati.gov.it, catalogo nazionale open data | verificata | https://www.dati.gov.it/ | no | HTTP 200; catalogo nazionale dei dati aperti della PA, cataloghi federati; dataset scaricabili, licenze aperte; verifica 2026-12-07 |
| it | Startupbusiness, notizie su round e investimenti | verificata | https://www.startupbusiness.it/ | no | HTTP 200; sezione «Funding News» con round e investitori, articoli in chiaro; HTML, nessuna API; verifica 2026-12-07 |
| it | EconomyUp, notizie startup | verificata | https://www.economyup.it/ | no | HTTP 200; sezioni startup per settore, articoli in chiaro; HTML, nessuna API; verifica 2026-12-07 |
| it | Sezione speciale startup innovative (Registro Imprese) | esclusa | https://startup.registroimprese.it/ | no | HTTP 200 ma la risposta è una pagina di sfida anti-bot (script TSPD), nessun contenuto né elenco XLS raggiungibile da client automatico; nessun accesso machine-readable; verifica 2026-12-07 |
| it | CDP Venture Capital | esclusa | https://www.cdpventurecapital.it/ | no | non raggiungibile dal sandbox: errore TLS (certificato self-signed nella catena del proxy), HTTP 000; verifica 2026-12-07 |
| it | StartupItalia | esclusa | https://startupitalia.eu/ | no | HTTP 403 al client automatico; verifica 2026-12-07 |
| de | Handelsregister (Registerportal) | verificata | https://www.handelsregister.de/ | no | HTTP 200 dopo redirect a /rp_web/welcome.xhtml; «Normale Suche», «Erweiterte Suche», «Registerbekanntmachungen»; interfaccia web JSF, nessuna API pubblica; verifica 2026-12-07 |
| de | Unternehmensregister | verificata | https://www.unternehmensregister.de/ | no | HTTP 200 dopo redirect a /de; ricerca e Jahresabschlussunterlagen consultabili; alcune funzioni con Registrierung; nessuna API pubblica vista; verifica 2026-12-07 |
| de | High-Tech Gründerfonds, portfolio | verificata | https://www.htgf.de/en/portfolio/ | no | HTTP 200; pagina «Portfolio» con le società partecipate dal fondo seed pubblico; HTML, nessuna API; verifica 2026-12-07 |
| de | Gründerszene (Business Insider) | esclusa | https://www.businessinsider.de/gruenderszene/ | parziale | HTTP 200, ma articoli «Plus» dietro abbonamento (Abo, Pur-Abo); fonte in abbonamento; verifica 2026-12-07 |
| fr | API Recherche d'entreprises (data.gouv.fr) | verificata | https://recherche-entreprises.api.gouv.fr/search?q=bpifrance | no | HTTP 200; JSON con «total_results» e «siren», senza chiave; API REST gratuita; verifica 2026-12-07 |
| fr | BODACC, annunci legali e API open data | verificata | https://www.bodacc.fr/ | no | HTTP 200 dopo redirect a /pages/home/; menu «API»; l'endpoint https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/records risponde 200 in JSON senza chiave (total_count 51679735); verifica 2026-12-07 |
| fr | Maddyness, notizie startup e levées de fonds | verificata | https://www.maddyness.com/ | no | HTTP 200; articoli in chiaro, abbonamento solo alla newsletter; HTML, nessuna API; verifica 2026-12-07 |
| fr | Annuaire des Entreprises (interfaccia web) | esclusa | https://annuaire-entreprises.data.gouv.fr/ | no | prima 302/307 in loop su se stessa, poi HTTP 403 con cookie; usare la API Recherche d'entreprises sopra; verifica 2026-12-07 |
| fr | Bpifrance | esclusa | https://www.bpifrance.fr/ | no | HTTP 403 al client automatico; verifica 2026-12-07 |
| uk | Companies House, ricerca società | verificata | https://find-and-update.company-information.service.gov.uk/ | no | HTTP 200; servizio GOV.UK di ricerca società gratuito, senza login; HTML; verifica 2026-12-07 |
| uk | Companies House API (Developer Hub) | verificata | https://developer.company-information.service.gov.uk/get-started | no | HTTP 200; API REST con chiave gratuita previa registrazione di un account; senza chiave api.company-information.service.gov.uk risponde 401; verifica 2026-12-07 |
| uk | UKTN, notizie tech UK | esclusa | https://www.uktech.news/ | parziale | HTTP 200, ma overlay di paywall: «Access premium articles... £12 per month»; fonte in abbonamento; verifica 2026-12-07 |
| uk | British Business Bank | esclusa | https://www.british-business-bank.co.uk/ | no | HTTP 403 al client automatico; verifica 2026-12-07 |
| eu | European Investment Fund (EIF) | verificata | https://www.eif.org/ | no | HTTP 200; prodotti equity, mandati InvestEU, storie dal portfolio; HTML, nessuna API; verifica 2026-12-07 |
| eu | European Innovation Council, funding opportunities | verificata | https://eic.ec.europa.eu/eic-funding-opportunities_en | no | HTTP 200; bandi Accelerator e Pathfinder; HTML; la radice del sito porta a una pagina di scelta lingua; verifica 2026-12-07 |
| eu | EU-Startups, notizie | verificata | https://www.eu-startups.com/ | parziale | HTTP 200; articoli su round («raises», «funding») in chiaro; Premium Reports e database sono a parte, vedi riga sotto; verifica 2026-12-07 |
| eu | EU-Startups, Startup e Investor Database | esclusa | https://www.eu-startups.com/directory/ | sì | HTTP 403, pagina di sfida Cloudflare «Just a moment...»; il menu la affianca a Premium; nessun accesso machine-readable; verifica 2026-12-07 |
| eu | Dealroom | esclusa | https://dealroom.co/pricing | sì | HTTP 200; pagina prezzi: Premium €250 per seat al mese, €30.000 l'anno per 10 seat; solo prova di 3 giorni; verifica 2026-12-07 |
| eu | Crunchbase | esclusa | https://www.crunchbase.com/buy/select-product | sì | HTTP 200; pagina «Product Pricing» con «Start Free Trial» e «Talk With Sales»; dati completi in abbonamento (Crunchbase Pro); verifica 2026-12-07 |
