#!/usr/bin/env python3
"""Static site generator: foreclosure help site for Doug (Coldwell Banker). EN + ES.
Edit the CONFIG block, then run: python3 build.py"""
import os, json, html

OUT = "/home/claude/site"

# ================= CONFIG — swap placeholders here =================
C = {
  "site": "Next Step Home NJ",            # working name — placeholder
  "domain": "https://www.example.com",     # final domain
  "agent": "Doug [Last Name]",
  "office": "[Coldwell Banker Office Name]",  # exact licensed brokerage name
  "office_addr": "[Office Street Address, Town, NJ ZIP]",
  "phone": "(000) 000-0000",
  "tel": "+10000000000",
  "email": "[email@example.com]",
  "license": "[NJ License #]",
  "form_action": "#",                      # e.g. Formspree / Cloudflare endpoint
}

TOWNS = [
  ("newark","Newark","Essex"),("jersey-city","Jersey City","Hudson"),
  ("paterson","Paterson","Passaic"),("elizabeth","Elizabeth","Union"),
  ("clifton","Clifton","Passaic"),("passaic","Passaic","Passaic"),
  ("union-city","Union City","Hudson"),("bayonne","Bayonne","Hudson"),
  ("east-orange","East Orange","Essex"),("hackensack","Hackensack","Bergen"),
]

# ================= SVG art (stick figures, line icons) =================
def svg_keep():
    return '''<svg viewBox="0 0 200 160" role="img" aria-label="A person standing safely in front of their home" fill="none" stroke="#1f2d3a" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
<circle cx="168" cy="30" r="13" fill="#f5dcaa" stroke="#e9b35a"/>
<path d="M18 142h164" stroke="#5f8b7a"/>
<path d="M30 142V78l50-40 50 40v64" fill="#e6efe9"/>
<path d="M20 86l60-50 60 50"/>
<rect x="66" y="104" width="28" height="38" rx="3" fill="#fff"/>
<rect x="40" y="88" width="18" height="16" rx="2" fill="#fff"/><rect x="102" y="88" width="18" height="16" rx="2" fill="#fff"/>
<circle cx="158" cy="88" r="9" fill="#fff"/>
<path d="M158 97v26M158 123l-10 19M158 123l10 19M158 105l-14-10"/><path class="wave" d="M158 105l13-12"/>
<path class="beat" d="M178 70c-3-6-12-4-10 3l10 9 10-9c2-7-7-9-10-3z" fill="#e98a7a" stroke="#d9705f" stroke-width="2"/>
</svg>'''

def svg_sell():
    return '''<svg viewBox="0 0 200 160" role="img" aria-label="A person walking forward toward a fresh start" fill="none" stroke="#1f2d3a" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
<circle cx="170" cy="32" r="13" fill="#f5dcaa" stroke="#e9b35a"/>
<g class="sunray"><path d="M150 32h-8M170 12v-6M186 18l5-5M190 32h8M170 52v6" stroke="#e9b35a"/></g>
<path d="M14 142h172" stroke="#3f6f9a"/>
<path d="M22 142V100l28-22 28 22v42" fill="#e5eef6"/>
<path d="M16 104l34-29 34 29"/>
<rect x="42" y="118" width="16" height="24" rx="2" fill="#fff"/>
<path d="M96 132c18-2 40-8 76-30" stroke="#3f6f9a" stroke-dasharray="2 9"/>
<path d="M166 96l8 5-4 9" stroke="#3f6f9a"/>
<g class="walker"><circle cx="122" cy="80" r="9" fill="#fff"/>
<path d="M121 89l-3 26M118 115l-12 26M118 115l12 26M120 98l-12 10M120 98l14 6"/>
<rect x="132" y="96" width="16" height="14" rx="2" fill="#fff"/></g>
</svg>'''

ICONS = {
 "phone":'<svg viewBox="0 0 24 24" fill="none" stroke="#3d6b5a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2"/></svg>',
 "shield":'<svg viewBox="0 0 24 24" fill="none" stroke="#3d6b5a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>',
 "people":'<svg viewBox="0 0 24 24" fill="none" stroke="#3d6b5a" stroke-width="1.8" stroke-linecap="round"><circle cx="8" cy="7" r="3"/><circle cx="17" cy="8" r="2.5"/><path d="M2 20c0-3.5 2.7-6 6-6s6 2.5 6 6M14 15c.9-.6 1.9-1 3-1 2.8 0 5 2.2 5 5"/></svg>',
 "map":'<svg viewBox="0 0 24 24" fill="none" stroke="#3f6f9a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6-7-11a7 7 0 0114 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 "book":'<svg viewBox="0 0 24 24" fill="none" stroke="#3f6f9a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2zM4 5v16"/></svg>',
 "heart":'<svg viewBox="0 0 24 24" fill="none" stroke="#3f6f9a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-8-4.6-8-10.2A4.3 4.3 0 0112 7a4.3 4.3 0 018 2.8C20 15.4 12 20 12 20z"/></svg>',
}
LOGO = '<svg class="brand-mark" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="11" fill="#5f8b7a"/><path d="M10 21l10-8 10 8v9H10z" fill="#fff"/><path d="M17 30v-6h6v6" fill="#5f8b7a"/><circle cx="29" cy="11" r="3.5" fill="#e9b35a"/></svg>'
EHO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 11l9-7 9 7v10H3z"/><path d="M8 13h8M8 16h8"/></svg>'

# ================= Strings =================
T = {
"en": {
 "lang":"en","other":"es","other_label":"Español",
 "tag":"Foreclosure help in North Jersey",
 "nav":[("index","Home"),("keep","Keep My Home"),("sell","Sell My Home"),("resources","Resources"),("areas/index","Areas"),("about","About Doug"),("contact","Contact")],
 "top_l":"Behind on your mortgage? You have more options than you think.",
 "top_r":"Call or text","menu":"Menu","skip":"Skip to content",
 "cta_h":"Talk it through — free, private, no pressure.",
 "cta_p":"A short, confidential call to understand where you stand and what your options are.",
 "cta_b":"Get a free consultation",
 "foot_nav":"Explore","foot_help":"Free help right now",
 "foot_dis":( "{agent} is a real estate salesperson licensed in New Jersey, affiliated with {office}, Licensed Real Estate Broker. "
   "Each Coldwell Banker® office is independently owned and operated. Coldwell Banker® is a registered trademark of Coldwell Banker Real Estate LLC. "
   "{site} is not associated with the government, and our service is not approved by the government or your lender. "
   "We are not a law firm, a foreclosure consultant, a lender, or a housing counseling agency, and nothing on this site is legal, tax, or financial advice. "
   "We never charge upfront fees and we do not buy homes from homeowners in foreclosure. Results are not guaranteed; any short sale requires lender approval."),
 "eho":"Equal Housing Opportunity",
 "legal_link":"Disclosures & Privacy",
 # ---- home
 "home_title":"Facing Foreclosure in North Jersey? Calm, Clear Help",
 "home_desc":"Facing foreclosure in New Jersey? Learn your options to keep your home or sell it on your terms, plus free government and legal resources.",
 "eyebrow":"You're not alone — and it's not too late",
 "h1":"Take a breath. Let's find your next step together.",
 "lead":"Whether you want to stay in your home or move forward with a fresh start, we'll walk you through your options in plain language — with no judgment and no pressure.",
 "keep_l":"I want to keep my house","keep_s":"Explore ways to catch up, change your loan, or buy time — and get connected to free help.","keep_go":"Show me my options →",
 "sell_l":"I want to sell my house","sell_s":"Sell on your terms, protect what equity you can, and move forward with dignity.","sell_go":"Show me how →",
 "unsure":'Not sure yet? That\'s completely okay. <a href="{p}contact.html">Talk it through with Doug</a> — free and confidential.',
 "calm":["Free, confidential consultation","No upfront fees — ever","English & Español","Licensed NJ real estate professional"],
 "how_h":"How it works","how_p":"Three simple steps. You stay in control the whole way.",
 "how":[("Tell us what's happening","A short, private conversation about your situation — any notices you've received, your timeline, and what matters most to you."),
        ("See your options clearly","We explain what's possible — keeping, selling, or a short sale — and connect you with free HUD-approved counselors and legal aid when that's the right fit."),
        ("Choose your path","You decide. If selling makes sense, Doug handles the sale. If keeping your home is the goal, we point you to the right free resources.")],
 "know_h":"What to know right now","know_p":"New Jersey has protections for homeowners. Here are a few to know about.",
 "know":[("shield","NJ is a court-based foreclosure state","In New Jersey, foreclosures go through the court system. That process takes time — and time gives you options."),
         ("people","Free mediation may be available","The NJ Judiciary runs a free Foreclosure Mediation Program to help homeowners and lenders discuss alternatives."),
         ("phone","Free counseling exists","HUD-approved housing counselors help homeowners at no or low cost. Be wary of anyone who asks for money upfront.")],
 "scam_h":"Protect yourself from foreclosure scams",
 "scam":"Never pay upfront fees for help saving your home, never sign over your deed to a stranger, and never stop talking to your lender because someone tells you to. Real help starts free.",
 "faq_h":"Common questions",
 "faq":[("I just got a letter from my lender. Is it too late?","Usually not. Many options are available early in the process, and New Jersey's court-based system takes time. The sooner you reach out, the more choices you typically have."),
        ("Do you charge for the consultation?","No. The consultation is free and confidential. If you decide to sell, Doug is paid a commission at closing like any real estate sale — never upfront."),
        ("Can you stop my foreclosure?","No one can honestly promise that. What we can do is explain your options, help you sell if that's your choice, and connect you with free counselors and legal aid for keep-your-home options."),
        ("What is a short sale?","A short sale is when your lender agrees to let you sell for less than what you owe. It requires lender approval and may have tax and credit effects — talk to a tax professional and attorney."),
        ("Do you speak Spanish?","Yes — this whole site is available in Spanish, and Spanish-language help is available.")],
 # ---- keep
 "keep_title":"Keep My Home — Options to Avoid Foreclosure in NJ",
 "keep_desc":"Want to keep your home in New Jersey? Learn about repayment plans, loan modifications, forbearance, foreclosure mediation, and free counseling.",
 "keep_h1":"I want to keep my house","keep_lead":"Staying in your home may be possible. Here are the most common paths — and where to get free, trusted help with each one.",
 "keep_opts_h":"Common ways homeowners stay",
 "keep_opts":[("Reinstatement","Paying the past-due amount (plus fees) in one sum to bring the loan current. Sometimes possible with family help or savings."),
   ("Repayment plan","Your lender adds part of the past-due amount to your regular payments over a set period until you're caught up."),
   ("Forbearance","A temporary pause or reduction of payments during a hardship, such as a job loss or medical issue. It must be repaid later."),
   ("Loan modification","A permanent change to your loan — like the interest rate or term — to make payments more affordable. Ask your servicer or a HUD-approved counselor."),
   ("Foreclosure mediation","If you've been served a foreclosure complaint, New Jersey's free court mediation program may help you and your lender reach an alternative."),
   ("Refinancing","If you have equity and steady income, a new loan may replace the old one. A housing counselor can help you weigh this.")],
 "keep_role_h":"How we help with keeping your home",
 "keep_role":"Doug is a licensed real estate professional — not a lawyer, lender, or foreclosure consultant. For keep-your-home options, the right move is free expert help, and we'll connect you to it. We never charge for referrals.",
 "keep_steps_h":"Do these three things this week",
 "keep_steps":[("Open every letter","Don't ignore mail from your lender or the court. Deadlines matter, especially after you're served with a complaint."),
   ("Call a HUD-approved housing counselor","Free or low-cost. Call (800) 569-4287 or 1-800-NJ-HOUSE for NJ programs."),
   ("Talk to legal aid if you've been served","Legal Services of New Jersey: 1-888-576-5529 (for eligible homeowners).")],
 "keep_cta":"Not sure keeping is realistic? Compare it with selling →",
 # ---- sell
 "sell_title":"Sell My Home Before Foreclosure — North Jersey Help",
 "sell_desc":"Selling your home before foreclosure in North Jersey? Learn how a traditional sale or short sale works and how a licensed Coldwell Banker agent can help.",
 "sell_h1":"I want to sell my house","sell_lead":"Selling can protect your credit, preserve equity, and give you a fresh start on your own timeline. Here's how it works.",
 "sell_opts_h":"Ways to sell",
 "sell_opts":[("Traditional sale","If your home is worth more than you owe, selling may let you pay off the loan and keep the remaining equity — often the strongest outcome."),
   ("Short sale","If you owe more than the home is worth, your lender may approve a sale for less than the balance. Lender approval is required and not guaranteed."),
   ("Deed in lieu of foreclosure","Voluntarily transferring the home to the lender. This is between you and your lender — talk to an attorney before signing anything.")],
 "sell_why_h":"Why sell with a licensed agent",
 "sell_why":[("Market exposure","Your home is marketed to real buyers — not just investors looking for a discount — through MLS and Coldwell Banker® marketing."),
   ("Someone in your corner","As your listing agent, Doug represents you, works with your lender's timeline, and keeps you informed at every step."),
   ("No upfront cost","Commission is paid at closing from the sale, as with any home sale. You never pay upfront.")],
 "sell_note":"A short sale or deed in lieu may have tax and credit consequences. Please consult a tax professional and a New Jersey attorney before deciding.",
 "sell_steps_h":"What selling looks like",
 "sell_steps":[("Free consultation","We review your timeline, any court dates, and what you owe versus what your home may be worth."),
   ("Pricing & prep","A market analysis and a simple plan to get your home ready — no big expenses."),
   ("List & market","Your home goes on the market with professional marketing."),
   ("Lender coordination","For a short sale, the offer is submitted to your lender for approval."),
   ("Close & move forward","You close, move on your timeline, and start fresh.")],
 # ---- resources
 "res_title":"Free Foreclosure Resources in New Jersey",
 "res_desc":"Free and low-cost foreclosure help in New Jersey: government programs, HUD-approved housing counselors, legal aid, mediation, and scam warnings.",
 "res_h1":"Resources","res_lead":"Free and trusted help for New Jersey homeowners. You don't need to pay anyone to access these.",
 "res_groups":[
  ("Government & court programs","gov","Government",[
    ("NJ Housing & Mortgage Finance Agency (NJHMFA)","Free foreclosure prevention counseling through its Foreclosure Mediation Assistance Program — even before you're in foreclosure.","1-800-NJ-HOUSE","https://www.nj.gov/dca/hmfa/consumers/foreclosure/"),
    ("NJ Courts — Foreclosure Mediation","The Judiciary's free mediation program for eligible owner-occupants of 1–4 family homes, including pre-foreclosure mediation.","","https://www.njcourts.gov/self-help/foreclosure"),
    ("HUD Housing Counselor Locator","Find a HUD-approved housing counseling agency near you. Interpreters available.","(800) 569-4287","https://www.hud.gov/findacounselor"),
    ("CFPB — Mortgage Help","Plain-language guides on avoiding foreclosure from the Consumer Financial Protection Bureau.","","https://www.consumerfinance.gov/housing/"),
    ("NJ Dept. of Banking & Insurance","File a complaint about a mortgage servicer or lender.","1-800-446-7467","https://www.nj.gov/dobi/")]),
  ("Free legal help","legal","Legal aid",[
    ("Legal Services of New Jersey (LSNJ)","Free legal advice for eligible low-income residents. Help available in all languages.","1-888-576-5529","https://www.lsnj.org/"),
    ("LSNJLAW — Foreclosure guides","Free self-help information on the NJ foreclosure process, mediation, and sheriff's sales.","","https://www.lsnjlaw.org/legal-topics/housing")]),
  ("Avoid scams","free","Consumer",[
    ("NJ Division of Consumer Affairs","Report suspected foreclosure rescue scams and learn the warning signs.","","https://www.njconsumeraffairs.gov/"),
    ("FTC — Mortgage relief scams","How to spot and report mortgage assistance scams.","","https://consumer.ftc.gov/")]),
  ("Our services","ours","Paid at closing",[
    ("Free consultation with Doug","Talk through your situation and options. Confidential, no obligation.","","contact.html"),
    ("Listing & short sale representation","Licensed real estate representation if you choose to sell. Commission is paid at closing — never upfront.","","sell.html")])],
 "res_verify":"Phone numbers and programs can change. Please confirm details directly with each organization.",
 "glossary_h":"Words you may hear",
 "glossary":[("Notice of Intention to Foreclose (NOI)","A letter lenders generally must send before filing foreclosure in NJ, giving you time to cure the default."),
   ("Complaint & Summons","The court papers that start a foreclosure case. Read them carefully — there are deadlines to respond."),
   ("Sheriff's sale","The public auction of a foreclosed property, run by the county sheriff's office."),
   ("Short sale","A sale for less than the loan balance, with the lender's approval."),
   ("Loss mitigation","Your servicer's term for alternatives to foreclosure, like modifications and repayment plans.")],
 # ---- about
 "about_title":"About Doug — Coldwell Banker Agent for Foreclosure Help",
 "about_desc":"Meet Doug, a licensed New Jersey real estate professional with Coldwell Banker who helps homeowners facing foreclosure understand their options.",
 "about_h1":"About Doug",
 "about_ph":"Professional photo of Doug<br><small>(warm, approachable, natural light)</small>",
 "about_body":[
   "<span class='ph'>[Placeholder — Doug's story in 2–3 sentences: how long he's been in real estate, where he lives, and why he focuses on helping homeowners facing foreclosure.]</span>",
   "Doug is a licensed New Jersey real estate professional affiliated with <b>{office}</b>. He works with homeowners across North Jersey who are behind on their mortgage and want honest guidance about what comes next.",
   "<span class='ph'>[Placeholder — personal touch: family, community involvement, languages spoken, a short quote like “Nobody should have to figure this out alone.”]</span>"],
 "about_vals_h":"What you can expect",
 "about_vals":[("Honesty first","If selling isn't right for you, Doug will tell you — and point you toward free help."),
   ("Respect & privacy","Your situation stays confidential. No judgment, ever."),
   ("Clear communication","Plain language, quick replies, and updates at every step.")],
 "creds_h":"Credentials",
 "creds":["Licensed NJ Real Estate Salesperson — {license}","Affiliated with {office}","<span class='ph'>[Designations — e.g., short sale / distressed property certifications, if any]</span>","<span class='ph'>[Years of experience · homes sold · areas served]</span>"],
 # ---- areas
 "areas_title":"North Jersey Areas We Serve — Foreclosure Help",
 "areas_desc":"Foreclosure help across North Jersey: Newark, Jersey City, Paterson, Elizabeth, Clifton, Passaic, Union City, Bayonne, East Orange and Hackensack.",
 "areas_h1":"Areas we serve","areas_lead":"Local help across North Jersey's largest communities. Choose your town for local resources.",
 "county":"County",
 "town_title":"Foreclosure Help in {town}, NJ — Keep or Sell Your Home",
 "town_desc":"Facing foreclosure in {town}, {county} County, NJ? Free resources, options to keep your home, and help selling on your terms.",
 "town_h1":"Foreclosure help in {town}, NJ",
 "town_lead":"If you're a {town} homeowner behind on your mortgage, you have options. Here's where to start.",
 "town_local_h":"Local things to know",
 "town_local":[ "{town} is in <b>{county} County</b>. In New Jersey, foreclosure cases are handled by the Superior Court, and sheriff's sales are conducted by the <b>{county} County Sheriff's Office</b>.",
   "Free HUD-approved housing counselors serve {county} County homeowners — call (800) 569-4287 and enter your ZIP code.",
   "<span class='ph'>[Optional local detail — Doug's experience in {town}, neighborhoods served, a short local testimonial with permission.]</span>"],
 "town_paths_h":"Choose your path",
 # ---- contact
 "contact_title":"Free, Confidential Foreclosure Consultation — Contact Doug",
 "contact_desc":"Request a free, confidential consultation about foreclosure options in North Jersey. English and Spanish.",
 "contact_h1":"Let's talk — free and confidential","contact_lead":"Share as much or as little as you're comfortable with. Doug will reach out within one business day.",
 "f_name":"Full name","f_phone":"Phone","f_email":"Email","f_town":"Town","f_goal":"What are you leaning toward?",
 "f_goals":["Not sure yet","Keep my house","Sell my house"],
 "f_stage":"Where are things right now?","f_stages":["Behind on payments","Received a letter from lender","Served with court papers","Sheriff's sale scheduled","Prefer not to say"],
 "f_lang":"Preferred language","f_msg":"Anything else you'd like to share? (optional)",
 "f_consent":"By submitting, I agree to be contacted by {agent} of {office} by phone, text, or email about my inquiry. Consent is not a condition of any service. Message/data rates may apply. Reply STOP to opt out. See our <a href='{p}legal.html'>Privacy Policy</a>.",
 "f_send":"Send my request","f_urgent":"Have a sheriff's sale date coming up soon?","f_urgent_p":"Please contact a New Jersey attorney or Legal Services of New Jersey (1-888-576-5529) right away. Time-sensitive legal deadlines may apply.",
 "contact_side_h":"Prefer to call?","contact_side":"Call or text Doug directly:",
 # ---- legal
 "legal_title":"Disclosures, Terms & Privacy Policy",
 "legal_desc":"Important disclosures, terms of use, and privacy policy.",
 "legal_h1":"Disclosures & Privacy",
 "legal_draft":"Draft for review — have a New Jersey attorney and the brokerage's compliance team approve this page before launch.",
}}

T["es"] = {
 "lang":"es","other":"en","other_label":"English",
 "tag":"Ayuda con ejecución hipotecaria en el norte de NJ",
 "nav":[("index","Inicio"),("keep","Conservar mi casa"),("sell","Vender mi casa"),("resources","Recursos"),("areas/index","Áreas"),("about","Sobre Doug"),("contact","Contacto")],
 "top_l":"¿Atrasado con su hipoteca? Tiene más opciones de las que cree.",
 "top_r":"Llame o envíe texto","menu":"Menú","skip":"Saltar al contenido",
 "cta_h":"Hablemos — gratis, privado y sin presión.",
 "cta_p":"Una llamada breve y confidencial para entender su situación y sus opciones.",
 "cta_b":"Consulta gratuita",
 "foot_nav":"Explorar","foot_help":"Ayuda gratuita ahora",
 "foot_dis":("{agent} es un vendedor de bienes raíces con licencia en Nueva Jersey, afiliado a {office}, Licensed Real Estate Broker. "
   "Cada oficina de Coldwell Banker® es de propiedad y operación independiente. Coldwell Banker® es una marca registrada de Coldwell Banker Real Estate LLC. "
   "{site} no está asociado con el gobierno, y nuestro servicio no está aprobado por el gobierno ni por su prestamista. "
   "No somos un bufete de abogados, consultor de ejecución hipotecaria, prestamista ni agencia de asesoría de vivienda, y nada en este sitio es asesoría legal, fiscal o financiera. "
   "Nunca cobramos tarifas por adelantado y no compramos casas a propietarios en ejecución hipotecaria. No se garantizan resultados; toda venta corta requiere la aprobación del prestamista."),
 "eho":"Igualdad de Oportunidades en la Vivienda",
 "legal_link":"Divulgaciones y Privacidad",
 "home_title":"¿Enfrenta una ejecución hipotecaria en NJ? Ayuda clara y tranquila",
 "home_desc":"¿Enfrenta una ejecución hipotecaria en Nueva Jersey? Conozca sus opciones para conservar o vender su casa, y recursos gratuitos del gobierno y legales.",
 "eyebrow":"No está solo — y no es demasiado tarde",
 "h1":"Respire. Encontremos juntos su próximo paso.",
 "lead":"Ya sea que quiera quedarse en su casa o empezar de nuevo, le explicamos sus opciones en palabras sencillas — sin juicios y sin presión.",
 "keep_l":"Quiero conservar mi casa","keep_s":"Conozca formas de ponerse al día, cambiar su préstamo o ganar tiempo — y reciba ayuda gratuita.","keep_go":"Ver mis opciones →",
 "sell_l":"Quiero vender mi casa","sell_s":"Venda a su manera, proteja el capital que pueda y siga adelante con dignidad.","sell_go":"Ver cómo →",
 "unsure":'¿Todavía no está seguro? Está bien. <a href="{p}contact.html">Hable con Doug</a> — gratis y confidencial.',
 "calm":["Consulta gratuita y confidencial","Nunca cobramos por adelantado","Español e inglés","Profesional de bienes raíces con licencia en NJ"],
 "how_h":"Cómo funciona","how_p":"Tres pasos sencillos. Usted tiene el control en todo momento.",
 "how":[("Cuéntenos qué está pasando","Una conversación breve y privada sobre su situación: avisos recibidos, plazos y lo que más le importa."),
        ("Entienda sus opciones","Le explicamos lo posible — conservar, vender o una venta corta — y lo conectamos con consejeros aprobados por HUD y ayuda legal gratuita cuando corresponda."),
        ("Elija su camino","Usted decide. Si vender tiene sentido, Doug se encarga de la venta. Si quiere conservar su casa, le indicamos los recursos gratuitos adecuados.")],
 "know_h":"Lo que debe saber ahora","know_p":"Nueva Jersey tiene protecciones para los propietarios. Estas son algunas.",
 "know":[("shield","En NJ la ejecución pasa por los tribunales","En Nueva Jersey, las ejecuciones hipotecarias pasan por el sistema judicial. Ese proceso toma tiempo — y el tiempo le da opciones."),
         ("people","Puede haber mediación gratuita","El Poder Judicial de NJ ofrece un Programa de Mediación gratuito para ayudar a propietarios y prestamistas a buscar alternativas."),
         ("phone","Existe asesoría gratuita","Los consejeros de vivienda aprobados por HUD ayudan sin costo o a bajo costo. Desconfíe de quien le pida dinero por adelantado.")],
 "scam_h":"Protéjase de las estafas",
 "scam":"Nunca pague tarifas por adelantado para salvar su casa, nunca firme la escritura a favor de un desconocido y nunca deje de hablar con su prestamista porque alguien se lo diga. La ayuda real empieza gratis.",
 "faq_h":"Preguntas frecuentes",
 "faq":[("Recibí una carta de mi prestamista. ¿Es demasiado tarde?","Por lo general, no. Hay muchas opciones al inicio del proceso, y el sistema judicial de NJ toma tiempo. Mientras antes nos contacte, más opciones suele tener."),
        ("¿Cobran por la consulta?","No. La consulta es gratuita y confidencial. Si decide vender, Doug recibe una comisión al cierre como en cualquier venta — nunca por adelantado."),
        ("¿Pueden detener mi ejecución hipotecaria?","Nadie puede prometerlo honestamente. Lo que sí hacemos es explicarle sus opciones, ayudarle a vender si así lo decide y conectarlo con consejeros y ayuda legal gratuitos."),
        ("¿Qué es una venta corta?","Es cuando su prestamista acepta que venda por menos de lo que debe. Requiere aprobación del prestamista y puede tener efectos fiscales y en su crédito — consulte a un profesional de impuestos y a un abogado."),
        ("¿Hablan español?","Sí — todo este sitio está en español y hay ayuda disponible en español.")],
 "keep_title":"Conservar mi casa — Opciones para evitar la ejecución en NJ",
 "keep_desc":"¿Quiere conservar su casa en Nueva Jersey? Planes de pago, modificaciones de préstamo, indulgencia, mediación y asesoría gratuita.",
 "keep_h1":"Quiero conservar mi casa","keep_lead":"Quedarse en su casa puede ser posible. Estos son los caminos más comunes — y dónde obtener ayuda gratuita y confiable.",
 "keep_opts_h":"Formas comunes de quedarse",
 "keep_opts":[("Restablecimiento (reinstatement)","Pagar el monto atrasado (más cargos) de una sola vez para poner el préstamo al día."),
   ("Plan de pagos","Su prestamista agrega parte del monto atrasado a sus pagos regulares durante un tiempo hasta que se ponga al día."),
   ("Indulgencia (forbearance)","Una pausa o reducción temporal de pagos durante una dificultad, como pérdida de empleo o enfermedad. Debe pagarse después."),
   ("Modificación del préstamo","Un cambio permanente al préstamo — tasa o plazo — para que los pagos sean más accesibles. Pregunte a su administrador o a un consejero aprobado por HUD."),
   ("Mediación de ejecución hipotecaria","Si le notificaron una demanda de ejecución, el programa gratuito de mediación de los tribunales de NJ puede ayudarle a llegar a una alternativa."),
   ("Refinanciamiento","Si tiene capital e ingresos estables, un nuevo préstamo podría reemplazar el actual. Un consejero de vivienda le ayuda a evaluarlo.")],
 "keep_role_h":"Cómo ayudamos si quiere conservar su casa",
 "keep_role":"Doug es un profesional de bienes raíces con licencia — no es abogado, prestamista ni consultor de ejecuciones hipotecarias. Para conservar su casa, lo correcto es la ayuda experta gratuita, y lo conectamos con ella. Nunca cobramos por referencias.",
 "keep_steps_h":"Haga estas tres cosas esta semana",
 "keep_steps":[("Abra todas las cartas","No ignore el correo de su prestamista ni del tribunal. Los plazos importan, sobre todo si le notificaron una demanda."),
   ("Llame a un consejero aprobado por HUD","Gratis o de bajo costo. Llame al (800) 569-4287 o al 1-800-NJ-HOUSE para programas de NJ."),
   ("Hable con ayuda legal si le notificaron","Legal Services of New Jersey: 1-888-576-5529 (para propietarios que califiquen).")],
 "keep_cta":"¿No está seguro de poder conservarla? Compárelo con vender →",
 "sell_title":"Vender mi casa antes de la ejecución — Norte de NJ",
 "sell_desc":"¿Vender su casa antes de la ejecución hipotecaria en el norte de NJ? Cómo funciona una venta tradicional o venta corta con un agente de Coldwell Banker.",
 "sell_h1":"Quiero vender mi casa","sell_lead":"Vender puede proteger su crédito, conservar capital y darle un nuevo comienzo a su ritmo. Así funciona.",
 "sell_opts_h":"Formas de vender",
 "sell_opts":[("Venta tradicional","Si su casa vale más de lo que debe, vender puede permitirle pagar el préstamo y quedarse con el capital restante — a menudo el mejor resultado."),
   ("Venta corta (short sale)","Si debe más de lo que vale la casa, su prestamista podría aprobar una venta por menos del saldo. Requiere aprobación y no está garantizada."),
   ("Escritura en lugar de ejecución","Transferir voluntariamente la casa al prestamista. Es un acuerdo entre usted y su prestamista — consulte a un abogado antes de firmar.")],
 "sell_why_h":"Por qué vender con un agente con licencia",
 "sell_why":[("Más compradores","Su casa se promociona a compradores reales — no solo a inversionistas buscando descuentos — por MLS y el marketing de Coldwell Banker®."),
   ("Alguien de su lado","Como su agente, Doug lo representa, trabaja con los plazos de su prestamista y lo mantiene informado."),
   ("Sin costo por adelantado","La comisión se paga al cierre, como en cualquier venta. Nunca paga por adelantado.")],
 "sell_note":"Una venta corta o escritura en lugar de ejecución puede tener consecuencias fiscales y en su crédito. Consulte a un profesional de impuestos y a un abogado de Nueva Jersey antes de decidir.",
 "sell_steps_h":"Cómo es el proceso de venta",
 "sell_steps":[("Consulta gratuita","Revisamos sus plazos, fechas de tribunal y lo que debe frente a lo que podría valer su casa."),
   ("Precio y preparación","Un análisis de mercado y un plan sencillo para preparar su casa — sin grandes gastos."),
   ("Publicar y promocionar","Su casa sale al mercado con marketing profesional."),
   ("Coordinación con el prestamista","En una venta corta, la oferta se envía a su prestamista para su aprobación."),
   ("Cerrar y seguir adelante","Cierra la venta, se muda a su ritmo y empieza de nuevo.")],
 "res_title":"Recursos gratuitos sobre ejecución hipotecaria en NJ",
 "res_desc":"Ayuda gratuita o de bajo costo en Nueva Jersey: programas del gobierno, consejeros aprobados por HUD, ayuda legal, mediación y alertas de estafas.",
 "res_h1":"Recursos","res_lead":"Ayuda gratuita y confiable para propietarios en Nueva Jersey. No necesita pagarle a nadie para acceder a estos recursos.",
 "res_groups":[
  ("Programas del gobierno y tribunales","gov","Gobierno",[
    ("Agencia de Vivienda e Hipotecas de NJ (NJHMFA)","Asesoría gratuita para prevenir la ejecución hipotecaria, incluso antes de estar en ejecución.","1-800-NJ-HOUSE","https://www.nj.gov/dca/hmfa/consumers/foreclosure/"),
    ("Tribunales de NJ — Mediación","Programa gratuito de mediación para propietarios que viven en casas de 1 a 4 familias, incluida mediación previa a la ejecución.","","https://www.njcourts.gov/self-help/foreclosure"),
    ("Localizador de consejeros de HUD","Encuentre una agencia de asesoría aprobada por HUD cerca de usted. Hay intérpretes.","(800) 569-4287","https://www.hud.gov/findacounselor"),
    ("CFPB — Ayuda hipotecaria","Guías en lenguaje sencillo de la Oficina para la Protección Financiera del Consumidor.","","https://www.consumerfinance.gov/es/"),
    ("Depto. de Banca y Seguros de NJ","Presente una queja sobre su administrador o prestamista hipotecario.","1-800-446-7467","https://www.nj.gov/dobi/")]),
  ("Ayuda legal gratuita","legal","Ayuda legal",[
    ("Legal Services of New Jersey (LSNJ)","Asesoría legal gratuita para residentes de bajos ingresos que califiquen. Ayuda en todos los idiomas.","1-888-576-5529","https://www.lsnj.org/"),
    ("LSNJLAW — Guías","Información gratuita sobre el proceso de ejecución en NJ, mediación y ventas del sheriff.","","https://www.lsnjlaw.org/legal-topics/housing")]),
  ("Evite estafas","free","Consumidor",[
    ("División de Asuntos del Consumidor de NJ","Denuncie posibles estafas de rescate hipotecario y conozca las señales de alerta.","","https://www.njconsumeraffairs.gov/"),
    ("FTC — Estafas de alivio hipotecario","Cómo identificar y denunciar estafas de asistencia hipotecaria.","","https://consumidor.ftc.gov/")]),
  ("Nuestros servicios","ours","Pago al cierre",[
    ("Consulta gratuita con Doug","Hable sobre su situación y opciones. Confidencial y sin compromiso.","","contact.html"),
    ("Representación para vender o venta corta","Representación de bienes raíces con licencia si decide vender. La comisión se paga al cierre — nunca por adelantado.","","sell.html")])],
 "res_verify":"Los teléfonos y programas pueden cambiar. Confirme los detalles directamente con cada organización.",
 "glossary_h":"Términos que puede escuchar",
 "glossary":[("Aviso de Intención de Ejecutar (NOI)","Una carta que el prestamista generalmente debe enviar antes de iniciar la ejecución en NJ, dándole tiempo para ponerse al día."),
   ("Demanda y citación","Los documentos judiciales que inician el caso. Léalos con cuidado — hay plazos para responder."),
   ("Venta del sheriff","La subasta pública de la propiedad, realizada por la oficina del sheriff del condado."),
   ("Venta corta","Una venta por menos del saldo del préstamo, con aprobación del prestamista."),
   ("Mitigación de pérdidas","El término de su administrador para alternativas a la ejecución, como modificaciones y planes de pago.")],
 "about_title":"Sobre Doug — Agente de Coldwell Banker",
 "about_desc":"Conozca a Doug, profesional de bienes raíces con licencia en Nueva Jersey con Coldwell Banker, que ayuda a propietarios en ejecución hipotecaria.",
 "about_h1":"Sobre Doug",
 "about_ph":"Foto profesional de Doug<br><small>(cálida, accesible, luz natural)</small>",
 "about_body":[
   "<span class='ph'>[Marcador — la historia de Doug en 2–3 frases: años en bienes raíces, dónde vive y por qué ayuda a propietarios en ejecución hipotecaria.]</span>",
   "Doug es un profesional de bienes raíces con licencia en Nueva Jersey, afiliado a <b>{office}</b>. Trabaja con propietarios del norte de NJ que están atrasados con su hipoteca y quieren orientación honesta.",
   "<span class='ph'>[Marcador — toque personal: familia, comunidad, idiomas, una frase como “Nadie debería pasar por esto solo.”]</span>"],
 "about_vals_h":"Lo que puede esperar",
 "about_vals":[("Honestidad primero","Si vender no es lo mejor para usted, Doug se lo dirá — y lo orientará hacia ayuda gratuita."),
   ("Respeto y privacidad","Su situación es confidencial. Sin juicios."),
   ("Comunicación clara","Lenguaje sencillo, respuestas rápidas y actualizaciones en cada paso.")],
 "creds_h":"Credenciales",
 "creds":["Vendedor de bienes raíces con licencia en NJ — {license}","Afiliado a {office}","<span class='ph'>[Designaciones — p. ej., certificaciones en ventas cortas, si aplica]</span>","<span class='ph'>[Años de experiencia · casas vendidas · áreas]</span>"],
 "areas_title":"Áreas que servimos en el norte de NJ",
 "areas_desc":"Ayuda con ejecución hipotecaria en el norte de NJ: Newark, Jersey City, Paterson, Elizabeth, Clifton, Passaic, Union City, Bayonne, East Orange y Hackensack.",
 "areas_h1":"Áreas que servimos","areas_lead":"Ayuda local en las comunidades más grandes del norte de Nueva Jersey. Elija su ciudad.",
 "county":"Condado de",
 "town_title":"Ayuda con ejecución hipotecaria en {town}, NJ",
 "town_desc":"¿Enfrenta una ejecución hipotecaria en {town}, condado de {county}, NJ? Recursos gratuitos y opciones para conservar o vender su casa.",
 "town_h1":"Ayuda con ejecución hipotecaria en {town}, NJ",
 "town_lead":"Si es propietario en {town} y está atrasado con su hipoteca, tiene opciones. Empiece aquí.",
 "town_local_h":"Información local",
 "town_local":["{town} está en el <b>condado de {county}</b>. En Nueva Jersey, los casos de ejecución los maneja el Tribunal Superior, y las ventas del sheriff las realiza la <b>Oficina del Sheriff del condado de {county}</b>.",
   "Hay consejeros de vivienda aprobados por HUD para propietarios del condado de {county} — llame al (800) 569-4287 e ingrese su código postal.",
   "<span class='ph'>[Detalle local opcional — experiencia de Doug en {town}, vecindarios, un testimonio local con permiso.]</span>"],
 "town_paths_h":"Elija su camino",
 "contact_title":"Consulta gratuita y confidencial — Contacte a Doug",
 "contact_desc":"Solicite una consulta gratuita y confidencial sobre opciones ante la ejecución hipotecaria en el norte de NJ. Español e inglés.",
 "contact_h1":"Hablemos — gratis y confidencial","contact_lead":"Comparta solo lo que le resulte cómodo. Doug le contactará dentro de un día hábil.",
 "f_name":"Nombre completo","f_phone":"Teléfono","f_email":"Correo electrónico","f_town":"Ciudad","f_goal":"¿Hacia qué se inclina?",
 "f_goals":["Aún no lo sé","Conservar mi casa","Vender mi casa"],
 "f_stage":"¿En qué etapa está?","f_stages":["Atrasado con los pagos","Recibí una carta del prestamista","Me notificaron documentos judiciales","Hay fecha de venta del sheriff","Prefiero no decir"],
 "f_lang":"Idioma preferido","f_msg":"¿Algo más que quiera compartir? (opcional)",
 "f_consent":"Al enviar, acepto que {agent} de {office} me contacte por teléfono, texto o correo sobre mi consulta. El consentimiento no es condición para ningún servicio. Pueden aplicarse tarifas de mensajes/datos. Responda STOP para cancelar. Vea nuestra <a href='{p}legal.html'>Política de Privacidad</a>.",
 "f_send":"Enviar solicitud","f_urgent":"¿Tiene una venta del sheriff próxima?","f_urgent_p":"Contacte de inmediato a un abogado de Nueva Jersey o a Legal Services of New Jersey (1-888-576-5529). Puede haber plazos legales urgentes.",
 "contact_side_h":"¿Prefiere llamar?","contact_side":"Llame o envíe un texto a Doug:",
 "legal_title":"Divulgaciones, Términos y Política de Privacidad",
 "legal_desc":"Divulgaciones importantes, términos de uso y política de privacidad.",
 "legal_h1":"Divulgaciones y Privacidad",
 "legal_draft":"Borrador para revisión — un abogado de Nueva Jersey y el equipo de cumplimiento de la oficina deben aprobar esta página antes del lanzamiento.",
}

LEGAL = {
"en":"""
<h2>Real estate licensing</h2>
<p>{agent} is a real estate salesperson licensed by the New Jersey Real Estate Commission ({license}) and affiliated with <b>{office}</b>, Licensed Real Estate Broker, {office_addr}. Each Coldwell Banker® office is independently owned and operated. Coldwell Banker® and the Coldwell Banker logos are trademarks of Coldwell Banker Real Estate LLC. This website is operated by {agent} and is not the official website of Coldwell Banker Real Estate LLC.</p>
<h2>Not affiliated with the government or your lender</h2>
<p>{site} is not associated with the government, and our service is not approved by the government or your lender. Even if you use our services, your lender may not agree to a short sale or any other alternative to foreclosure.</p>
<h2>No legal, tax, or financial advice</h2>
<p>Information on this site is general and educational. It is not legal, tax, accounting, or financial advice, and no attorney-client relationship is created by using this site. Foreclosure involves strict legal deadlines. Please consult a New Jersey attorney about your specific situation, and a tax professional about the tax consequences of any short sale or deed in lieu of foreclosure.</p>
<h2>What we do — and don't do</h2>
<ul>
<li>We provide licensed real estate brokerage services, including listing and selling homes and short sale representation.</li>
<li>We do not offer loan modifications, do not negotiate loan terms for a fee, and are not a foreclosure consultant, law firm, lender, or HUD-approved housing counseling agency.</li>
<li>We never charge upfront fees. Real estate commissions are paid only at closing, as agreed in a written listing agreement.</li>
<li>We do not purchase homes from homeowners in foreclosure or ask homeowners to transfer their deed to us.</li>
<li>Results are not guaranteed. Any short sale requires approval from your lender(s).</li>
<li>Referrals to government programs, housing counselors, and legal aid are free. We receive no compensation for them.</li>
</ul>
<h2>Fair housing</h2>
<p>We are committed to the Fair Housing Act and Equal Housing Opportunity. We do not discriminate on the basis of race, color, religion, sex, disability, familial status, national origin, or any other class protected under federal or New Jersey law.</p>
<h2>Privacy policy</h2>
<p><b>What we collect:</b> information you choose to submit (name, phone, email, town, and details about your situation) and basic, anonymous website analytics.<br>
<b>How we use it:</b> only to respond to your inquiry and provide the services you request.<br>
<b>What we never do:</b> sell or rent your personal information. Mobile numbers and SMS consent are never shared with third parties for marketing.<br>
<b>Text messages:</b> by providing your number and checking the consent box, you agree to receive messages about your inquiry. Message frequency varies. Message/data rates may apply. Reply STOP to opt out or HELP for help.<br>
<b>Your choices:</b> contact us at {email} to access, correct, or delete your information.</p>
<h2>Accessibility</h2>
<p>We want this site to be usable by everyone. If you have trouble accessing any content, contact us at {phone} or {email} and we'll help.</p>
<p><small>Last updated: [Date]</small></p>
""",
"es":"""
<h2>Licencia de bienes raíces</h2>
<p>{agent} es un vendedor de bienes raíces con licencia de la Comisión de Bienes Raíces de Nueva Jersey ({license}), afiliado a <b>{office}</b>, Licensed Real Estate Broker, {office_addr}. Cada oficina de Coldwell Banker® es de propiedad y operación independiente. Coldwell Banker® y sus logotipos son marcas de Coldwell Banker Real Estate LLC. Este sitio es operado por {agent} y no es el sitio oficial de Coldwell Banker Real Estate LLC.</p>
<h2>Sin afiliación con el gobierno ni con su prestamista</h2>
<p>{site} no está asociado con el gobierno, y nuestro servicio no está aprobado por el gobierno ni por su prestamista. Aunque use nuestros servicios, su prestamista podría no aceptar una venta corta ni otra alternativa a la ejecución hipotecaria.</p>
<h2>No es asesoría legal, fiscal ni financiera</h2>
<p>La información de este sitio es general y educativa. No es asesoría legal, fiscal, contable ni financiera, y usar este sitio no crea una relación abogado-cliente. La ejecución hipotecaria tiene plazos legales estrictos. Consulte a un abogado de Nueva Jersey sobre su caso y a un profesional de impuestos sobre las consecuencias de una venta corta o escritura en lugar de ejecución.</p>
<h2>Lo que hacemos — y lo que no</h2>
<ul>
<li>Ofrecemos servicios de corretaje de bienes raíces con licencia, incluida la venta de casas y la representación en ventas cortas.</li>
<li>No ofrecemos modificaciones de préstamos, no negociamos términos de préstamos a cambio de una tarifa y no somos consultores de ejecución hipotecaria, bufete de abogados, prestamista ni agencia de asesoría aprobada por HUD.</li>
<li>Nunca cobramos por adelantado. Las comisiones se pagan solo al cierre, según un contrato de venta por escrito.</li>
<li>No compramos casas a propietarios en ejecución hipotecaria ni les pedimos que nos transfieran la escritura.</li>
<li>No se garantizan resultados. Toda venta corta requiere la aprobación de su(s) prestamista(s).</li>
<li>Las referencias a programas del gobierno, consejeros de vivienda y ayuda legal son gratuitas. No recibimos compensación por ellas.</li>
</ul>
<h2>Vivienda justa</h2>
<p>Estamos comprometidos con la Ley de Vivienda Justa y la Igualdad de Oportunidades en la Vivienda. No discriminamos por raza, color, religión, sexo, discapacidad, estado familiar, origen nacional ni ninguna otra categoría protegida por la ley federal o de Nueva Jersey.</p>
<h2>Política de privacidad</h2>
<p><b>Qué recopilamos:</b> la información que usted decide enviar (nombre, teléfono, correo, ciudad y detalles de su situación) y analíticas básicas y anónimas del sitio.<br>
<b>Cómo la usamos:</b> solo para responder a su consulta y prestar los servicios que solicite.<br>
<b>Lo que nunca hacemos:</b> vender ni alquilar su información personal. Los números móviles y el consentimiento de SMS nunca se comparten con terceros para marketing.<br>
<b>Mensajes de texto:</b> al dar su número y marcar la casilla, acepta recibir mensajes sobre su consulta. La frecuencia varía. Pueden aplicarse tarifas. Responda STOP para cancelar o HELP para ayuda.<br>
<b>Sus opciones:</b> escríbanos a {email} para acceder, corregir o eliminar su información.</p>
<h2>Accesibilidad</h2>
<p>Queremos que todos puedan usar este sitio. Si tiene dificultades, llámenos al {phone} o escriba a {email}.</p>
<p><small>Última actualización: [Fecha]</small></p>
"""}

# ================= helpers =================
def fmt(s, **kw):
    d = dict(C); d.update(kw); return s.format(**d)

def page(lang, path, title, desc, body, active=None):
    t = T[lang]
    depth = path.count("/") + (1 if lang=="es" else 0)
    p = "../"*depth                      # prefix to root of this language
    root = "../"*depth if lang=="en" else "../"*(depth)  # site root
    lp = p  # same-language root prefix
    # language root: en at site root, es at /es/
    lang_root = ("../"*path.count("/")) if lang=="es" else ("../"*path.count("/"))
    site_root = "../"*depth
    other_href = (site_root + ("es/" if lang=="en" else "") + path + ".html")
    lr = lang_root
    nav = "".join(f'<li><a href="{lr}{href}.html"{" aria-current=\"page\"" if href==active else ""}>{lab}</a></li>' for href,lab in t["nav"])
    nav += f'<li><a class="lang" href="{other_href}" hreflang="{t["other"]}" lang="{t["other"]}">{t["other_label"]}</a></li>'
    canon = C["domain"] + ("/es/" if lang=="es" else "/") + path + ".html"
    alt_en = C["domain"] + "/" + path + ".html"; alt_es = C["domain"] + "/es/" + path + ".html"
    help_list = "".join(f"<li>{a}: <b>{b}</b></li>" for a,b in [("HUD", "(800) 569-4287"),("NJHMFA","1-800-NJ-HOUSE"),("Legal Services of NJ","1-888-576-5529")])
    foot_nav = "".join(f'<li><a href="{lr}{h}.html">{l}</a></li>' for h,l in t["nav"][1:])
    schema = {"@context":"https://schema.org","@type":"RealEstateAgent","name":C["agent"],"parentOrganization":{"@type":"Organization","name":C["office"]},
              "telephone":C["phone"],"email":C["email"],"areaServed":[f"{n}, NJ" for _,n,_ in TOWNS],"knowsLanguage":["en","es"],"url":C["domain"]}
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | {C["site"]}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{alt_en}"><link rel="alternate" hreflang="es" href="{alt_es}"><link rel="alternate" hreflang="x-default" href="{alt_en}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website">
<link rel="preload" href="{site_root}assets/fonts/fraunces-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{site_root}assets/styles.css">
<script type="application/ld+json">{json.dumps(schema)}</script>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<div class="topbar"><div class="wrap"><span>{t["top_l"]}</span><span>{t["top_r"]}: <a href="tel:{C["tel"]}">{C["phone"]}</a></span></div></div>
<header class="site"><div class="wrap">
<a class="brand" href="{lr}index.html">{LOGO}<span><b>{C["site"]}</b><small>{t["tag"]}</small></span></a>
<button class="menu-btn" aria-expanded="false" aria-controls="nav">{t["menu"]}</button>
<nav class="main" id="nav" aria-label="Main"><ul>{nav}</ul></nav>
</div></header>
<main id="main">
{body.replace("{p}", lr)}
<section><div class="wrap"><div class="cta"><div><h2>{t["cta_h"]}</h2><p>{t["cta_p"]}</p></div><a class="btn" style="background:#fff;color:var(--ink)" href="{lr}contact.html">{t["cta_b"]}</a></div></div></section>
</main>
<footer class="site"><div class="wrap">
<div class="cols">
<div class="broker-id"><span class="office">{C["office"]}</span><span>Licensed Real Estate Broker</span><br><span class="agent-name">{C["agent"]} · NJ Licensed Real Estate Salesperson</span><br>{C["office_addr"]}<br><a href="tel:{C["tel"]}">{C["phone"]}</a> · {C["email"]}<br><span class="eho">{EHO} {t["eho"]}</span></div>
<div><h4>{t["foot_nav"]}</h4><ul>{foot_nav}<li><a href="{lr}legal.html">{t["legal_link"]}</a></li></ul></div>
<div><h4>{t["foot_help"]}</h4><ul>{help_list}</ul></div>
</div>
<div class="disclaim">{fmt(t["foot_dis"])}<br><br>© <span id="y"></span> {C["agent"]}. <a href="{lr}legal.html">{t["legal_link"]}</a></div>
</div></footer>
<script>
document.getElementById('y').textContent=new Date().getFullYear();
const b=document.querySelector('.menu-btn'),n=document.getElementById('nav');
b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
</script>
<script src="{site_root}assets/app.js" defer></script>
<nav class="mbar" aria-label="Quick actions"><a href="tel:{C['tel']}">{X[lang]['call']}</a><a href="sms:{C['tel']}">{X[lang]['text']}</a><a class="p" href="{lr}contact.html">{X[lang]['free']}</a></nav>
</body></html>'''

def write(lang, path, html_):
    full = os.path.join(OUT, ("es/" if lang=="es" else "") + path + ".html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full,"w",encoding="utf-8").write(html_)

def cards(items, cls=""):
    return "".join(f'<div class="card {cls}"><div class="ico">{ICONS[i]}</div><h3>{h}</h3><p>{p}</p></div>' for i,h,p in items)
def steps(items):
    return '<div class="steps">' + "".join(f'<div class="step"><div><h3>{h}</h3><p>{p}</p></div></div>' for h,p in items) + "</div>"
def options(items, cls=""):
    return "".join(f'<div class="option {cls}"><h3>{h}</h3><p>{p}</p></div>' for h,p in items)
def faq(items):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in items)
def doors(t):
    return f'''<div class="choice">
<a class="door keep" href="{{p}}keep.html">{svg_keep()}<span class="door-label">{t["keep_l"]}</span><span class="door-sub">{t["keep_s"]}</span><span class="go">{t["keep_go"]}</span></a>
<a class="door sell" href="{{p}}sell.html">{svg_sell()}<span class="door-label">{t["sell_l"]}</span><span class="door-sub">{t["sell_s"]}</span><span class="go">{t["sell_go"]}</span></a>
</div>'''

# ================= V2 strings & components =================
X = {
"en":{
 "call":"Call","text":"Text","free":"Free consult",
 "h1":"Behind on your mortgage? <em>Take a breath.</em> You still have options.",
 "lead":"Doug helps North Jersey homeowners understand what's happening, what's possible, and what to do next — in plain English or Spanish, with zero pressure.",
 "b1":"Find my path (60 sec)","b2":"Talk to Doug",
 "trust":["Free & confidential","No upfront fees","Se habla español","Licensed NJ agent"],
 "hv_t":"A message from Doug","hv_s":"Why I do this work — 60 seconds","hv_b":"Video placeholder",
 "doors_k":"Two paths. One honest conversation.","doors_h":"What would you like to do?",
 "st_k":"Where are you right now?","st_h":"Tap where you are in the process","st_p":"Every stage has options. The earlier you act, the more you have.",
 "stages":[
  ("1","Just fell behind","u1","Most options are open","You've missed one or more payments but haven't received court papers. This is the best time to act — lenders usually prefer to work things out.",["Call your servicer and ask about loss mitigation options","Talk to a free HUD-approved counselor: (800) 569-4287","If selling may be right, get a free home value review"]),
  ("2","Got a letter","u2","Act within weeks","A Notice of Intention to Foreclose (NOI) is generally sent before a foreclosure is filed in NJ. It explains how much you owe to catch up.",["Read the letter carefully and note every date","Ask NJHMFA about free pre-foreclosure counseling: 1-800-NJ-HOUSE","Compare keeping vs. selling with Doug — free"]),
  ("3","Served court papers","u3","Deadlines apply","A Complaint & Summons starts the court case. You may qualify for New Jersey's free Foreclosure Mediation Program.",["Don't ignore the papers — note the response deadline","Contact Legal Services of NJ: 1-888-576-5529","Ask about court mediation; explore a sale or short sale"]),
  ("4","Sheriff's sale scheduled","u4","Urgent — call today","A sale date has been set by the county sheriff's office. Some options may still exist, but time is very short.",["Call a New Jersey attorney or LSNJ immediately","Ask the sheriff's office about the sale date and any adjournment rights","Call Doug today if selling before the sale is an option"])],
 "st_do":"What to do next","st_cta":"Talk through my situation →",
 "qz_k":"Not sure which way to go?","qz_h":"Find your path in 3 quick questions",
 "quiz":[("How do you feel about staying in your home long-term?",[("I really want to stay",2),("I'm open either way",0),("I'm ready for a fresh start",-2)]),
         ("Could you afford your payment if the past-due amount were handled?",[("Yes, most likely",1),("I'm not sure",0),("No, it's too much now",-1)]),
         ("How soon do things need to change?",[("We have some time",1),("In the next few months",0),("As soon as possible",-1)])],
 "qr":{"keep":("Keeping your home may be worth exploring","Start with free counseling and the options to stay.","See keep-my-home options →","keep.html"),
       "sell":("Selling on your terms may be your best move","Protect equity and credit, and move forward on your timeline.","See how selling works →","sell.html"),
       "talk":("Let's talk it through together","Your situation could go either way — a free 15-minute call can make it clearer.","Book a free call →","contact.html")},
 "qback":"Start over","qnote":"This quiz is for general guidance only — not legal or financial advice.",
 "vid_k":"Watch & learn","vid_h":"Short videos, plain answers","vid_p":"Two-minute explainers you can watch on your phone — no jargon.",
 "vids":[("What happens in a NJ foreclosure?","The court process, step by step","2:30"),("Short sale vs. foreclosure","What's the difference for you?","3:00"),("5 foreclosure scams to avoid","Protect yourself and your home","2:00"),("¿Qué hago si recibo una carta?","En español","2:15")],
 "meet_k":"Meet Doug","meet_h":"Someone in your corner — not a call center.","meet_p":"<span class='ph'>[Placeholder — 2 sentences in Doug's voice: why he focuses on homeowners facing foreclosure and what he wants people to feel after talking to him.]</span>","meet_b":"More about Doug","sig":"— Doug",
 "mv_t":"Meet Doug","mv_s":"Vertical video · Reels / TikTok format",
 "t_k":"Real stories","t_h":"Homeowners who found their next step",
 "tests":[("[Placeholder — client quote about how Doug made a stressful time feel manageable. Use real reviews only, with written permission.]","[Client initials]","[Town], NJ · Sold before sheriff's sale"),
          ("[Placeholder — quote about feeling respected, not judged, and understanding options for the first time.]","[Client initials]","[Town], NJ · Short sale"),
          ("[Placeholder — Spanish-speaking client quote, e.g. “Por fin alguien me explicó todo en mi idioma.”]","[Client initials]","[Town], NJ · Connected to free counseling")],
 "t_note":"Placeholders only — replace with genuine client reviews (with permission) before launch.",
 "res_k":"Free help","res_h":"You never have to pay to get started","res_b":"See all free resources →",
},
"es":{
 "call":"Llamar","text":"Texto","free":"Consulta gratis",
 "h1":"¿Atrasado con su hipoteca? <em>Respire.</em> Todavía tiene opciones.",
 "lead":"Doug ayuda a propietarios del norte de NJ a entender qué está pasando, qué es posible y qué hacer — en español o inglés, sin ninguna presión.",
 "b1":"Encuentre su camino (60 seg)","b2":"Hable con Doug",
 "trust":["Gratis y confidencial","Sin cobros por adelantado","Se habla español","Agente con licencia en NJ"],
 "hv_t":"Un mensaje de Doug","hv_s":"Por qué hago este trabajo — 60 segundos","hv_b":"Espacio para video",
 "doors_k":"Dos caminos. Una conversación honesta.","doors_h":"¿Qué le gustaría hacer?",
 "st_k":"¿Dónde está ahora?","st_h":"Toque la etapa en la que se encuentra","st_p":"Cada etapa tiene opciones. Mientras antes actúe, más tendrá.",
 "stages":[
  ("1","Me atrasé","u1","Casi todas las opciones abiertas","Ha faltado a uno o más pagos pero no ha recibido documentos judiciales. Es el mejor momento para actuar — los prestamistas suelen preferir llegar a un acuerdo.",["Llame a su administrador y pregunte por opciones de mitigación de pérdidas","Hable con un consejero gratuito aprobado por HUD: (800) 569-4287","Si vender puede ser lo mejor, pida una evaluación gratuita de su casa"]),
  ("2","Recibí una carta","u2","Actúe en semanas","En NJ, generalmente se envía un Aviso de Intención de Ejecutar (NOI) antes de presentar la demanda. Indica cuánto debe para ponerse al día.",["Lea la carta con cuidado y anote cada fecha","Pregunte a NJHMFA por asesoría gratuita: 1-800-NJ-HOUSE","Compare conservar vs. vender con Doug — gratis"]),
  ("3","Me notificaron","u3","Hay plazos","La demanda y citación inician el caso judicial. Podría calificar para el Programa gratuito de Mediación de Nueva Jersey.",["No ignore los documentos — anote el plazo para responder","Contacte a Legal Services of NJ: 1-888-576-5529","Pregunte por la mediación; explore una venta o venta corta"]),
  ("4","Hay venta del sheriff","u4","Urgente — llame hoy","La oficina del sheriff del condado fijó una fecha de venta. Puede haber opciones, pero queda muy poco tiempo.",["Llame de inmediato a un abogado de NJ o a LSNJ","Pregunte a la oficina del sheriff por la fecha y los derechos de aplazamiento","Llame a Doug hoy si vender antes de la subasta es una opción"])],
 "st_do":"Qué hacer ahora","st_cta":"Hablar de mi situación →",
 "qz_k":"¿No sabe qué camino tomar?","qz_h":"Encuentre su camino en 3 preguntas",
 "quiz":[("¿Cómo se siente sobre quedarse en su casa a largo plazo?",[("Quiero quedarme",2),("Estoy abierto a ambas",0),("Estoy listo para empezar de nuevo",-2)]),
         ("¿Podría pagar su mensualidad si se resolviera lo atrasado?",[("Sí, probablemente",1),("No estoy seguro",0),("No, ya es demasiado",-1)]),
         ("¿Qué tan pronto necesita un cambio?",[("Tenemos algo de tiempo",1),("En los próximos meses",0),("Lo antes posible",-1)])],
 "qr":{"keep":("Vale la pena explorar conservar su casa","Empiece con asesoría gratuita y las opciones para quedarse.","Ver opciones para conservar →","keep.html"),
       "sell":("Vender a su manera podría ser lo mejor","Proteja su capital y crédito, y siga adelante a su ritmo.","Ver cómo funciona vender →","sell.html"),
       "talk":("Hablémoslo juntos","Su situación podría ir en cualquier dirección — una llamada gratuita de 15 minutos puede aclararla.","Reservar llamada gratis →","contact.html")},
 "qback":"Empezar de nuevo","qnote":"Este cuestionario es solo orientación general — no es asesoría legal ni financiera.",
 "vid_k":"Mire y aprenda","vid_h":"Videos cortos, respuestas claras","vid_p":"Explicaciones de dos minutos para ver en su teléfono — sin tecnicismos.",
 "vids":[("¿Qué pasa en una ejecución en NJ?","El proceso judicial, paso a paso","2:30"),("Venta corta vs. ejecución","¿Cuál es la diferencia para usted?","3:00"),("5 estafas que debe evitar","Protéjase usted y su casa","2:00"),("What if I get a letter?","In English","2:15")],
 "meet_k":"Conozca a Doug","meet_h":"Alguien de su lado — no un centro de llamadas.","meet_p":"<span class='ph'>[Marcador — 2 frases en la voz de Doug: por qué ayuda a propietarios en ejecución y cómo quiere que se sientan después de hablar con él.]</span>","meet_b":"Más sobre Doug","sig":"— Doug",
 "mv_t":"Conozca a Doug","mv_s":"Video vertical · formato Reels / TikTok",
 "t_k":"Historias reales","t_h":"Propietarios que encontraron su próximo paso",
 "tests":[("[Marcador — cita de cliente sobre cómo Doug hizo manejable un momento difícil. Use solo reseñas reales, con permiso por escrito.]","[Iniciales]","[Ciudad], NJ · Vendió antes de la subasta"),
          ("[Marcador — cita sobre sentirse respetado, sin juicios, y entender sus opciones por primera vez.]","[Iniciales]","[Ciudad], NJ · Venta corta"),
          ("[Marcador — cita en español, p. ej. “Por fin alguien me explicó todo en mi idioma.”]","[Iniciales]","[Ciudad], NJ · Conectado con asesoría gratuita")],
 "t_note":"Solo marcadores — reemplace con reseñas reales (con permiso) antes del lanzamiento.",
 "res_k":"Ayuda gratuita","res_h":"Nunca tiene que pagar para empezar","res_b":"Ver todos los recursos →",
}}

def video(title, sub, badge="", dur="", tall=False):
    b = f'<span class="badge">{badge}</span>' if badge else ""
    d = f'<span class="dur">{dur}</span>' if dur else ""
    # paste a YouTube/Vimeo embed URL into data-embed to activate
    return f'<button class="video{" tall" if tall else ""}" data-embed="" aria-label="{html.escape(title)}">{b}<div><div class="play"></div><div class="vt">{title}</div><div class="vs">{sub}</div></div>{d}</button>'

def sec_videos(x):
    cards_ = "".join(f'<div class="vcard">{video(t,"",x["hv_b"],d)}<h3>{t}</h3><p>{s}</p></div>' for t,s,d in x["vids"])
    return f'<section class="reveal"><div class="wrap"><div class="center"><span class="kicker">{x["vid_k"]}</span><h2>{x["vid_h"]}</h2><p class="intro">{x["vid_p"]}</p></div><div class="vgrid">{cards_}</div></div></section>'

def sec_stages(x):
    btns = "".join(f'<button class="stage-btn" role="tab" aria-selected="{"true" if i==0 else "false"}"><span class="dot">{n}</span><span class="l">{l}</span></button>' for i,(n,l,*_) in enumerate(x["stages"]))
    panels = "".join(f'<div class="stage-panel{" on" if i==0 else ""}" role="tabpanel"><div><span class="urg {u}">{ul}</span><h3>{l}</h3><p>{d}</p></div><div><h3>{x["st_do"]}</h3><ol>{"".join(f"<li>{s}</li>" for s in st)}</ol><a class="btn btn-ink" href="{{p}}contact.html" style="margin-top:8px">{x["st_cta"]}</a></div></div>' for i,(n,l,u,ul,d,st) in enumerate(x["stages"]))
    return f'<section class="alt reveal"><div class="wrap"><div class="center"><span class="kicker">{x["st_k"]}</span><h2>{x["st_h"]}</h2><p class="intro">{x["st_p"]}</p></div><div data-stages><div class="stages" role="tablist">{btns}</div>{panels}</div></div></section>'

def sec_quiz(x):
    qs = "".join(f'<div class="q"><span class="kicker">{i+1} / {len(x["quiz"])}</span><h3>{q}</h3><div class="qopts">{"".join(f"<button class=qopt data-s={sc}>{o}</button>" for o,sc in opts)}</div></div>' for i,(q,opts) in enumerate(x["quiz"]))
    art = {"keep":svg_keep(),"sell":svg_sell(),"talk":svg_keep()}
    rs = "".join(f'<div class="qres" data-r="{k}">{art[k]}<h3>{h}</h3><p>{p}</p><a class="btn {"btn-sage" if k=="keep" else "btn-sky" if k=="sell" else "btn-ink"}" href="{{p}}{href}">{b}</a><br><button class="qback">{x["qback"]}</button></div>' for k,(h,p,b,href) in x["qr"].items())
    return f'<section id="quiz" class="reveal"><div class="wrap"><div class="center"><span class="kicker">{x["qz_k"]}</span><h2>{x["qz_h"]}</h2></div><div class="quiz" data-quiz><div class="qbar"><i></i></div>{qs}{rs}<p style="font-size:.8rem;color:var(--ink-soft);margin:18px 0 0;text-align:center">{x["qnote"]}</p></div></div></section>'

def sec_tests(x):
    cs = "".join(f'<div class="tcard"><p>{q}</p><div class="who"><span class="av">★</span><span>{w}<small>{m}</small></span></div></div>' for q,w,m in x["tests"])
    return f'<section class="alt reveal"><div class="wrap"><div class="center"><span class="kicker">{x["t_k"]}</span><h2>{x["t_h"]}</h2></div><div class="tgrid" style="margin-top:28px">{cs}</div><p class="center" style="font-size:.82rem;color:var(--ink-soft);margin-top:16px">{x["t_note"]}</p></div></section>'

def sec_meet(x, t):
    return f'<section class="reveal"><div class="wrap meet">{video(x["mv_t"],x["mv_s"],x["hv_b"],"0:45",tall=True)}<div><span class="kicker">{x["meet_k"]}</span><h2>{x["meet_h"]}</h2><p>{x["meet_p"]}</p><p class="sig">{x["sig"]}</p><a class="btn btn-ghost" href="{{p}}about.html">{x["meet_b"]}</a></div></div></section>'

def home_v2(lang):
    t, x = T[lang], X[lang]
    return f'''<section class="hero2"><span class="blob a"></span><span class="blob b"></span><div class="wrap grid2">
<div><span class="eyebrow">{t["eyebrow"]}</span><h1>{x["h1"]}</h1><p class="lead">{x["lead"]}</p>
<div class="hero-btns"><a class="btn btn-ink" href="#quiz">{x["b1"]}</a><a class="btn btn-ghost" href="{{p}}contact.html">{x["b2"]}</a></div>
<div class="trust">{"".join(f"<span>{c}</span>" for c in x["trust"])}</div></div>
<div>{video(x["hv_t"],x["hv_s"],x["hv_b"],"1:00")}</div>
</div></section>
<section class="reveal" style="padding-top:20px"><div class="wrap center"><span class="kicker">{x["doors_k"]}</span><h2>{x["doors_h"]}</h2>{doors(t)}<p class="unsure">{t["unsure"]}</p></div></section>
{sec_stages(x)}
{sec_quiz(x)}
{sec_videos(x)}
{sec_meet(x,t)}
{sec_tests(x)}
<section class="reveal"><div class="wrap"><div class="center"><span class="kicker">{x["res_k"]}</span><h2>{x["res_h"]}</h2></div><div class="grid g3" style="margin-top:26px">{cards(t["know"])}</div>
<div class="note warn" style="margin-top:24px"><strong>{t["scam_h"]}</strong>{t["scam"]}</div>
<p class="center" style="margin-top:22px"><a class="btn btn-sage" href="{{p}}resources.html">{x["res_b"]}</a></p></div></section>
<section class="alt reveal"><div class="wrap" style="max-width:820px"><h2 class="center">{t["faq_h"]}</h2>{faq(t["faq"])}</div></section>'''

# ================= V3 storybook =================
Y = {
 "en":{"annot":"Pick one — you can always change your mind","jk":"your journey","jh":"Wherever you are on the path, there's a next step","jp":"Scroll along — find where you are today.","home_h":"Your next step","home_p":"Keep your home or start fresh — either way, you don't walk this part alone.","hand_v":"press play — it's short!","quiz_cta":"Not sure? Take the 60-second quiz →"},
 "es":{"annot":"Elija uno — siempre puede cambiar de opinión","jk":"su camino","jh":"Esté donde esté en el camino, hay un próximo paso","jp":"Desplácese — encuentre dónde está hoy.","home_h":"Su próximo paso","home_p":"Conservar su casa o empezar de nuevo — de cualquier forma, no recorre esta parte solo.","hand_v":"¡dele play — es corto!","quiz_cta":"¿No está seguro? Haga el cuestionario de 60 segundos →"}}

ARROW = '<svg viewBox="0 0 46 34" fill="none" stroke="#5f8b7a" stroke-width="2.2" stroke-linecap="round"><path d="M4 28C10 14 24 6 40 8"/><path d="M33 3l8 5-6 7"/></svg>'
FIG = '<svg class="walker-fig" viewBox="0 0 44 60" fill="none" stroke="#1f2d3a" stroke-width="3" stroke-linecap="round" aria-hidden="true"><circle cx="22" cy="10" r="7" fill="#fffdf9"/><path d="M22 17v20M22 37l-8 18M22 37l8 18M22 24l-10 8M22 24l11-6"/></svg>'
SUN = '<svg class="jsun" viewBox="0 0 90 90" aria-hidden="true"><g stroke="#e9b35a" stroke-width="3" stroke-linecap="round"><path d="M45 4v10M45 76v10M4 45h10M76 45h10M16 16l7 7M67 67l7 7M16 74l7-7M67 23l7-7"/></g><circle cx="45" cy="45" r="20" fill="#f5dcaa" stroke="#e9b35a" stroke-width="3"/></svg>'

def sec_journey(lang):
    x, y = X[lang], Y[lang]
    stops = "".join(f'<div class="stop"><span class="jmark">{n}</span><div class="card"><span class="urg {u}">{ul}</span><h3>{l}</h3><p>{d}</p><ul>{"".join(f"<li>{s}</li>" for s in st)}</ul></div></div>' for (n,l,u,ul,d,st) in x["stages"])
    t = T[lang]
    stops += f'<div class="stop home"><span class="jmark">🏠</span><div class="card"><h3>{y["home_h"]}</h3><p>{y["home_p"]}</p><a class="btn btn-sage" href="{{p}}keep.html">{t["keep_l"]}</a><a class="btn btn-sky" href="{{p}}sell.html">{t["sell_l"]}</a></div></div>'
    return f'''<section class="alt"><div class="wrap"><div class="center"><span class="kicker">{y["jk"]}</span><h2>{y["jh"]}</h2><p class="intro">{y["jp"]}</p></div>
<div class="journey"><svg class="jsvg" aria-hidden="true"><path class="jpath"/><path class="jdone"/></svg>{FIG}{SUN}{stops}</div></div></section>'''

def mini_doors(t):
    return f'''<div class="mini-doors choice" style="margin-left:0">
<a class="door keep" href="{{p}}keep.html">{svg_keep()}<span class="door-label">{t["keep_l"]}</span><span class="door-sub">{t["keep_s"]}</span><span class="go">{t["keep_go"]}</span></a>
<a class="door sell" href="{{p}}sell.html">{svg_sell()}<span class="door-label">{t["sell_l"]}</span><span class="door-sub">{t["sell_s"]}</span><span class="go">{t["sell_go"]}</span></a></div>'''

def home_v3(lang):
    t, x, y = T[lang], X[lang], Y[lang]
    return f'''<section class="hero2"><span class="blob a"></span><div class="wrap grid2">
<div><span class="eyebrow">{t["eyebrow"]}</span><h1>{x["h1"]}</h1><p class="lead">{x["lead"]}</p>
{mini_doors(t)}
<div class="annot">{ARROW}<span class="hand">{y["annot"]}</span></div>
<div class="trust">{"".join(f"<span>{c}</span>" for c in x["trust"])}</div></div>
<div class="hero-side">{video(x["hv_t"],x["hv_s"],x["hv_b"],"1:00")}<span class="hand">{y["hand_v"]}</span></div>
</div></section>
{sec_journey(lang)}
{sec_quiz(x)}
{sec_videos(x)}
{sec_meet(x,t)}
{sec_tests(x)}
<section class="reveal"><div class="wrap"><div class="center"><span class="kicker">{x["res_k"]}</span><h2>{x["res_h"]}</h2></div><div class="grid g3" style="margin-top:26px">{cards(t["know"])}</div>
<div class="note warn" style="margin-top:24px"><strong>{t["scam_h"]}</strong>{t["scam"]}</div>
<p class="center" style="margin-top:22px"><a class="btn btn-sage" href="{{p}}resources.html">{x["res_b"]}</a></p></div></section>
<section class="alt reveal"><div class="wrap" style="max-width:820px"><h2 class="center">{t["faq_h"]}</h2>{faq(t["faq"])}</div></section>'''

# ================= build pages =================
for lang in ("en","es"):
    t = T[lang]
    # HOME
    body = f'''<section class="hero"><div class="wrap">
<span class="eyebrow">{t["eyebrow"]}</span><h1>{t["h1"]}</h1><p class="lead">{t["lead"]}</p>
{doors(t)}
<p class="unsure">{t["unsure"]}</p>
<div class="calm">{"".join(f"<span>{c}</span>" for c in t["calm"])}</div>
</div></section>
<section class="alt"><div class="wrap"><h2 class="center">{t["how_h"]}</h2><p class="intro center">{t["how_p"]}</p>{steps(t["how"])}</div></section>
<section><div class="wrap"><h2 class="center">{t["know_h"]}</h2><p class="intro center">{t["know_p"]}</p><div class="grid g3">{cards(t["know"])}</div>
<div class="note warn" style="margin-top:24px"><strong>{t["scam_h"]}</strong>{t["scam"]}</div></div></section>
<section class="alt"><div class="wrap" style="max-width:820px"><h2 class="center">{t["faq_h"]}</h2>{faq(t["faq"])}</div></section>'''
    body = home_v3(lang)
    write(lang,"index",page(lang,"index",t["home_title"],t["home_desc"],body,"index"))

    # KEEP
    body = f'''<section class="page-head keep"><div class="wrap split"><div><h1>{t["keep_h1"]}</h1><p>{t["keep_lead"]}</p></div>{svg_keep()}</div></section>
<section><div class="wrap" style="max-width:860px"><h2>{t["keep_opts_h"]}</h2>{options(t["keep_opts"])}
<div class="note" style="margin-top:20px"><strong>{t["keep_role_h"]}</strong>{t["keep_role"]}</div></div></section>
<section class="alt"><div class="wrap"><h2 class="center">{t["keep_steps_h"]}</h2>{steps(t["keep_steps"])}
<p class="center" style="margin-top:24px"><a class="btn btn-sage" href="{{p}}resources.html">{t["nav"][3][1]} →</a> <a class="btn btn-ghost" href="{{p}}sell.html">{t["keep_cta"]}</a></p></div></section>'''
    body += sec_stages(X[lang]) + sec_videos(X[lang])
    write(lang,"keep",page(lang,"keep",t["keep_title"],t["keep_desc"],body,"keep"))

    # SELL
    body = f'''<section class="page-head sell"><div class="wrap split"><div><h1>{t["sell_h1"]}</h1><p>{t["sell_lead"]}</p><a class="btn btn-sky" href="{{p}}contact.html">{t["cta_b"]}</a></div>{svg_sell()}</div></section>
<section><div class="wrap" style="max-width:860px"><h2>{t["sell_opts_h"]}</h2>{options(t["sell_opts"],"sky")}
<div class="note" style="margin-top:20px">{t["sell_note"]}</div></div></section>
<section class="alt"><div class="wrap"><h2 class="center">{t["sell_why_h"]}</h2><div class="grid g3">{cards([(i,h,p) for i,(h,p) in zip(["map","shield","heart"],t["sell_why"])],"sky")}</div></div></section>
<section><div class="wrap"><h2 class="center">{t["sell_steps_h"]}</h2>{steps(t["sell_steps"])}</div></section>'''
    body += sec_videos(X[lang]) + sec_tests(X[lang])
    write(lang,"sell",page(lang,"sell",t["sell_title"],t["sell_desc"],body,"sell"))

    # RESOURCES
    groups = ""
    for gname, tagcls, taglabel, items in t["res_groups"]:
        cs = ""
        for name, desc, phone, url in items:
            ext = url.startswith("http")
            href = url if ext else "{p}"+url
            ph = f'<span class="phone">📞 {phone}</span>' if phone else ""
            target = ' target="_blank" rel="noopener"' if ext else ""
            cs += f'<div class="card res"><span class="tag {tagcls}">{taglabel}</span><h3>{name}</h3><p>{desc}</p>{ph}<a class="out" href="{href}"{target}>{"Visit website" if lang=="en" else "Visitar sitio"} →</a></div>'
        groups += f'<h2 style="margin-top:1.4em">{gname}</h2><div class="grid g2">{cs}</div>'
    gl = "".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a,b in t["glossary"])
    body = f'''<section class="page-head"><div class="wrap"><h1>{t["res_h1"]}</h1><p>{t["res_lead"]}</p></div></section>
<section style="padding-top:0"><div class="wrap">{groups}<p class="note" style="margin-top:24px">{t["res_verify"]}</p></div></section>
<section class="alt"><div class="wrap" style="max-width:820px"><h2 class="center">{t["glossary_h"]}</h2>{gl}</div></section>'''
    write(lang,"resources",page(lang,"resources",t["res_title"],t["res_desc"],body,"resources"))

    # ABOUT
    creds = "".join(f"<li>{fmt(c)}</li>" for c in t["creds"])
    body = f'''<section class="page-head"><div class="wrap"><h1>{t["about_h1"]}</h1></div></section>
<section style="padding-top:0"><div class="wrap agent">
<div class="photo-ph">{t["about_ph"]}</div>
<div><h2>{C["agent"]}</h2>{"".join(f"<p>{fmt(x)}</p>" for x in t["about_body"])}
<h3>{t["creds_h"]}</h3><ul>{creds}</ul>
<a class="btn btn-ink" href="{{p}}contact.html">{t["cta_b"]}</a></div></div></section>
<section class="alt"><div class="wrap"><h2 class="center">{t["about_vals_h"]}</h2><div class="grid g3">{cards([(i,h,p) for i,(h,p) in zip(["shield","heart","phone"],t["about_vals"])])}</div></div></section>'''
    body = body.replace('<div class="photo-ph">'+t["about_ph"]+'</div>', '<div>'+video(X[lang]["mv_t"],X[lang]["mv_s"],X[lang]["hv_b"],"0:45",tall=True)+'</div>') + sec_tests(X[lang])
    write(lang,"about",page(lang,"about",t["about_title"],t["about_desc"],body,"about"))

    # AREAS hub
    by_county = {}
    for slug,name,county in TOWNS: by_county.setdefault(county,[]).append((slug,name))
    hub = ""
    for county in sorted(by_county):
        lab = f"{county} {t['county']}" if lang=="en" else f"{t['county']} {county}"
        hub += f'<h2 style="margin-top:1.2em">{lab}</h2><div class="towns">' + "".join(f'<a class="town" href="{{p}}areas/{s}.html">{n}<small>{lab}</small></a>' for s,n in by_county[county]) + "</div>"
    body = f'''<section class="page-head"><div class="wrap"><h1>{t["areas_h1"]}</h1><p>{t["areas_lead"]}</p></div></section>
<section style="padding-top:0"><div class="wrap">{hub}</div></section>'''
    write(lang,"areas/index",page(lang,"areas/index",t["areas_title"],t["areas_desc"],body,"areas/index"))

    # TOWNS
    for slug,name,county in TOWNS:
        kw = dict(town=name, county=county)
        local = "".join(f"<li>{fmt(x,**kw)}</li>" for x in t["town_local"])
        others = "".join(f'<a class="town" href="{{p}}areas/{s}.html">{n}</a>' for s,n,_ in TOWNS if s!=slug)
        body = f'''<section class="page-head"><div class="wrap"><div class="crumbs"><a href="{{p}}areas/index.html">{t["areas_h1"]}</a> › {name}</div><h1>{fmt(t["town_h1"],**kw)}</h1><p>{fmt(t["town_lead"],**kw)}</p></div></section>
<section style="padding-top:0"><div class="wrap"><h2 class="center">{t["town_paths_h"]}</h2>{doors(t)}</div></section>
<section class="alt"><div class="wrap" style="max-width:860px"><h2>{t["town_local_h"]}</h2><ul>{local}</ul>
<div class="note warn" style="margin-top:20px"><strong>{t["scam_h"]}</strong>{t["scam"]}</div></div></section>
<section><div class="wrap"><h2>{t["areas_h1"]}</h2><div class="towns">{others}</div></div></section>'''
        body += sec_quiz(X[lang]) + sec_tests(X[lang])
        write(lang,f"areas/{slug}",page(lang,f"areas/{slug}",fmt(t["town_title"],**kw),fmt(t["town_desc"],**kw),body,"areas/index"))

    # CONTACT
    opts = lambda xs: "".join(f"<option>{x}</option>" for x in xs)
    town_opts = opts([n for _,n,_ in TOWNS] + (["Other"] if lang=="en" else ["Otra"]))
    body = f'''<section class="page-head"><div class="wrap"><h1>{t["contact_h1"]}</h1><p>{t["contact_lead"]}</p></div></section>
<section style="padding-top:0"><div class="wrap grid" style="grid-template-columns:1.4fr .8fr;gap:30px;align-items:start">
<form class="card" action="{C["form_action"]}" method="post">
<div class="row"><div><label for="n">{t["f_name"]}</label><input id="n" name="name" autocomplete="name" required></div>
<div><label for="ph">{t["f_phone"]}</label><input id="ph" name="phone" type="tel" autocomplete="tel" required></div></div>
<div class="row"><div><label for="em">{t["f_email"]}</label><input id="em" name="email" type="email" autocomplete="email"></div>
<div><label for="tw">{t["f_town"]}</label><select id="tw" name="town">{town_opts}</select></div></div>
<div class="row"><div><label for="g">{t["f_goal"]}</label><select id="g" name="goal">{opts(t["f_goals"])}</select></div>
<div><label for="st">{t["f_stage"]}</label><select id="st" name="stage">{opts(t["f_stages"])}</select></div></div>
<label for="lg">{t["f_lang"]}</label><select id="lg" name="language">{opts(["English","Español"] if lang=="en" else ["Español","English"])}</select>
<label for="m">{t["f_msg"]}</label><textarea id="m" name="message" rows="4"></textarea>
<label class="check"><input type="checkbox" name="consent" required> <span>{fmt(t["f_consent"],p="{p}")}</span></label>
<input type="hidden" name="site_language" value="{lang}">
<button class="btn btn-ink" type="submit" style="margin-top:10px">{t["f_send"]}</button>
</form>
<aside><div class="card"><h3>{t["contact_side_h"]}</h3><p>{t["contact_side"]}</p><p class="res"><a class="phone" href="tel:{C["tel"]}" style="font-size:1.3rem">{C["phone"]}</a></p><p>{C["email"]}</p></div>
<div class="note warn" style="margin-top:16px"><strong>{t["f_urgent"]}</strong>{t["f_urgent_p"]}</div></aside>
</div></section>'''
    body = body.replace('style="grid-template-columns:1.4fr .8fr', 'style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr))')
    write(lang,"contact",page(lang,"contact",t["contact_title"],t["contact_desc"],body,"contact"))

    # LEGAL
    body = f'''<section class="page-head"><div class="wrap"><h1>{t["legal_h1"]}</h1><p class="note" style="max-width:820px">{t["legal_draft"]}</p></div></section>
<section style="padding-top:0"><div class="wrap legal">{fmt(LEGAL[lang])}</div></section>'''
    write(lang,"legal",page(lang,"legal",t["legal_title"],t["legal_desc"],body))

# sitemap + robots
paths = ["index","keep","sell","resources","about","contact","legal","areas/index"] + [f"areas/{s}" for s,_,_ in TOWNS]
urls = "".join(f"<url><loc>{C['domain']}/{p}.html</loc></url><url><loc>{C['domain']}/es/{p}.html</loc></url>" for p in paths)
open(f"{OUT}/sitemap.xml","w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
open(f"{OUT}/robots.txt","w").write(f"User-agent: *\nAllow: /\nSitemap: {C['domain']}/sitemap.xml\n")
print("built", len(paths)*2, "pages")
