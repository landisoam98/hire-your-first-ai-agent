"""Mosca management version of the deck: English only, with the seminar parts taken out.

build.py calls build_mosca() after the seminar deck, so both decks come from the same slides:
  slides-mosca/*.html + index-mosca.html, thumbnails in thumbs-mosca/ (made by make_thumbs.py)

Change what Mosca sees here:
  ORDER   the running order, 1 list per section (slide keys as in build.py)
  EDITS   per slide: text swaps in the slide ('html'), its style ('css') or its speaker notes ('notes').
          Each swap must match exactly once, so a changed seminar slide fails loudly instead of drifting.
"""
import copy, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'slides-mosca'

ORDER = [
    ('Company intro', ['cover']),
    ('SuDu AI', ['imagine', 'video-figure', 'vision', 'the-map', 'five-stages', 'layers-3d']),
    ('The problem', ['section-problem', 'top-5-issues']),
    ('SuDu AI', ['faq', 'faq-data-safe', 'faq-hack']),
    ('SuDu AI', 'DEMO'),   # section page, demo note, then the 6 AI Agents (same as the seminar)
    ('SuDu AI', ['meme-pool', 'the-house', 'you-stay-the-boss']),
    ('Questions', ['questions']),
]

EDITS = {
    'cover': {
        'html': [('AI seminar for SQL Account users', 'Specially for Mosca')],
        'notes': [('Nothing. The MC welcomes the room and hands over in one sentence. Straight to slide 2.',
                   'Welcome the Mosca management team and thank them for their time. Then straight to slide 2.')]},
    'section-problem': {
        'html': [('<b>Tell us</b><span>your biggest problem</span>', '<b>Top 5 issues</b><span>what we hear most</span>'),
                 ('<b>Top 5 issues</b><span>what we hear most</span></div><div class="st u" style="--d:1.40s">',
                  '<b>Real cases</b><span>how each one starts</span></div><div class="st u" style="--d:1.40s">'),
                 ('<b>Your number</b><span>what it costs you</span>', '<b>The cost</b><span>what it costs you</span>')],
        'notes': [('One: you tell us your biggest problem, right now, on your phone. Two: the top 5 issues we hear most. Three: you put a number on what it costs you."\n\nNext: "Take out your phone."',
                   'One: the top 5 issues we hear most. Two: how each one starts, with real cases. Three: what it costs you."\n\nNext: "Here are the 5 problems we hear in almost every company we visit."')]},
    'top-5-issues': {
        'notes': [('"While your answers come in, here are the five problems', '"Here are the five problems'),
                  ('Do: let the hands go up; it is the same point the poll will make with data.\nNote: issue 5 is our suggestion; swap it for the room\'s top answer if the poll shows something else.\n', ''),
                  ('Next: "Let me show you how problem number one starts."', 'Next: "Before I show you the AI Agents, 3 questions you will probably ask."')]},
    'count-your-number': {
        'html': [('3 steps. Here is an example. Then do yours.', '3 steps. Here is an example.')],
        'html_re': [(r'<div class="foot2 r".*?</div></div>', '')],
        'notes': [('"Let\'s put a number on all five problems, your own number. Three steps.', '"Let\'s put a number on all five problems. Here is an example, in 3 steps.'),
                  (' Now work out your rough monthly staff cost and write it in your notes."\n\nDo: one minute of silence. Coaches help with the sums.\n', '"\n\n'),
                  ('Adjust for your audience.', 'Adjust it to Mosca\'s own staff cost.')]},
    'five-stages': {
        'notes': [('This is where most companies in this room are today.', 'This is where most companies are today.')]},
    'video-wms': {
        'html': [('Video: SuDu WMS &middot; seminar preview', 'Video: SuDu WMS &middot; preview')]},
    'video-figure': {   # Mosca has no Physical AI pages: the video leads straight to the vision
        'notes': [('Next: "So what did you just watch? It has a name: Physical AI."', 'Next: "That is where the world is going. And that is exactly what SuDu is building."')]},
    'faq-data-safe': {
        'notes': [('TO CONFIRM with the product team before the seminar:', 'TO CONFIRM with the product team before the meeting:')]},
    'faq-hack': {
        'notes': [('TO CONFIRM with the product team before the seminar:', 'TO CONFIRM with the product team before the meeting:')]},
    'faq': {   # Mosca shows 3 FAQs; the main deck's FAQ 4 (the house) sits elsewhere in Mosca
        'html': [('<div class="u" style="--d:1.70s"><span class="qm">?</span><small>FAQ 4</small><b>&ldquo;How do I<br>start?&rdquo;</b></div>', '')],
        'css': [('.fq { display:grid; grid-template-columns: repeat(4, 1fr); gap: 30px; margin-top: 100px; width: 1664px; }', '.fq { display:grid; grid-template-columns: repeat(3, 520px); gap: 40px; margin-top: 100px; }')],
        'notes': [('the 4 questions I get asked the most, at every seminar.', 'the 3 questions I get asked the most.'),
                  (' Four: how do I start?', ''),
                  ('Next: "Question 1."', 'Next: "Is our data safe?"')]},
    'uc-16': {
        'notes': [('Next: "So that is the whole team at work. So what is your next move?"',
                   'Next: "So that is the whole team at work. Now, be honest with me."')]},
    'meme-pool': {
        'notes': [('"Be honest, admins in the room.', '"Be honest.')]},
    'the-house': {   # the main deck uses this page as FAQ 4; Mosca keeps it as "AI is like a house"
        'html': [('<div class="qi"><span class="qm">?</span><small>FAQ 4</small><b>&ldquo;How do I<em class="sp">start</em>?&rdquo;</b></div>', '<div class="qi"><b>AI is like a<em class="sp">house</em></b></div>'),
                 ('<h1 class="h1 r" style="--d:.05s">How to start? <em>Build it like a house.</em></h1>', '<h1 class="h1 r" style="--d:.05s">AI is like a house</h1>')],
        'notes': [('(The question fills the screen. Let it sit, then Next: the house builds itself.) "The last question: how do I start? My answer: build it like a house. AI is like a house.', '(The title fills the screen. Let it sit, then Next: the house builds itself.) "AI is like a house.'),
                  ('Next: "Enough talking. Let me show you."', 'Next: "And 4 things the AI never does without you."')]},
    'you-stay-the-boss': {
        'notes': [('Now, would this work in your company? Let\'s find out."\n\nNext: "Now, let\'s get into your groups."',
                   'Now, how would this work at Mosca?"\n\nNext: "What would you like to ask?"')]},
    'questions': {
        'html': [('<p class="small r" style="--d:.7s">The seminar ends at 3:30 pm. The SuDu team is here until 5:45 pm.</p>', '')],
        'notes': [('Take questions for about ten minutes, then the lucky draw, then the closing line (slide 33).', 'Take questions.')]},
}


# ---------------------------------------------------------------------------------------------
# Mosca's own world. The deck is presented by Mosca's GM to Mosca management.
# Mosca Malaysia already runs SuDu for sales orders, MRP, purchasing, warehouse, assembly and
# delivery, with SQL Account for finance (the Sync Agent links them). The ask: add SuDu's AI Agents.
# Examples use Mosca products (RO-M Fusion strapping machines, sealing heads, PP strap coils).
# Customer and supplier names below are made up for illustration, not real accounts.
# ---------------------------------------------------------------------------------------------
DECK_TEXT = [   # every slide
    ('Maju Jaya Foods &middot; Web and mobile', 'Mosca &middot; Web and mobile'),
    ('Maju Jaya Foods · Web and mobile', 'Mosca · Web and mobile'),
    ('Jaya Grocer KL', 'Pasir Gudang Carton'), ('Jaya Grocer', 'Pasir Gudang Carton'),
    ('Kedai Ali', 'Kulai Timber'), ('Golden Palm Sdn Bhd', 'Johor Parts Supply'), ('Golden Palm', 'Johor Parts Supply'),
]
DECK_NOTES = [   # every speaker note
    ('Maju Jaya Foods, a sample company with sample data', 'sample data in Mosca’s world: machines, spare parts and PP strap'),
    ('on a sample company, Maju Jaya Foods, with sample data', 'with sample data in Mosca’s world'),
    ('Jaya Grocer', 'Pasir Gudang Carton'), ('Kedai Ali', 'Kulai Timber'), ('Golden Palm', 'Johor Parts Supply'),
    ('Note: sample company and sample data; the screen on the slide is an illustration of the real one.',
     'Note: sample data; the customer and supplier names are made up. The screen is an illustration of SuDu AI.'),
    ('Prep: historical prices to be prepared by Jordan Lee.\n', ''),
    ('Do: show it live on the real screen (web or mobile app), then come back to this slide.\n', ''),
    ('Do: show it live on the real screen (web or mobile app, WhatsApp), then come back to this slide.\n', ''),
    ('Do: show it live on the real screen (web or mobile app, routine, WhatsApp), then come back to this slide.\n', ''),
    ('Do: show it live on the real screen (web or mobile app, routine), then come back to this slide.\n', ''),
    ('Do: show it live on the real screen (web or mobile app, WhatsApp, routine), then come back to this slide.\n', ''),
]

MOSCA = {
    'cover': {
        'html': [('<img class="sql" src="../assets/sql-h-white.png" alt="SQL Account"><span class="pill">Official Partner</span>', '<img class="sql" src="../assets/logos/mosca-white.svg" alt="Mosca">')],
        'text': [('Hire Your First', 'Hire Mosca&rsquo;s First'),
                 ('What AI needs, what it does, and where your company should start.', 'We already run on SuDu. Next: AI Agents that do the daily work.')],
        'notes_set': 'Thank everyone for their time.\n\n"We already run our orders, MRP, purchasing, warehouse and assembly on SuDu, with SQL Account for finance. Today I want to show you the next step: SuDu’s AI Agents, digital staff that do the daily office work inside the system we already have, with us approving every step. First, a quick look at what AI really is."'},
    'ai-types': {
        'text': [('IN YOUR COMPANY', 'AT MOSCA'),
                 ('Who will pay late? What will run out?', 'Which parts will run short? Who will pay late?'),
                 ('Read a handwritten order or a bank slip', 'Read a supplier delivery note or a count sheet'),
                 ('A WhatsApp voice note becomes an order', 'A customer&rsquo;s voice note becomes an order'),
                 ('Product photos and promo videos, no studio', 'Machine photos and how-to videos, no studio'),
                 ('WhatsApp order &rarr; Sales Order, you approve', 'Customer order &rarr; Sales Order in SuDu, you approve'),
                 ('Mega Mart: 20 ctn Milo, Friday', 'Customer: 20 coil strap, Friday'), ('December: 1,240 cartons', 'December: 1,240 coils'),
                 ('10 ctn Milo &middot; deliver tomorrow', '10 coil strap &middot; deliver tomorrow'), ('>carton<', '>coil<'), ('>Milo<', '>strap<')],
        'notes': [('December, 1,240 cartons', 'December, 1,240 coils'), ('In your company: who will pay late, what will run out.', 'At Mosca: which parts will run short, which customer will pay late.'),
                  ('In your company: reading a handwritten order or a bank slip.', 'At Mosca: reading a supplier delivery note or a count sheet.'),
                  ('Your customer sends a voice note: Boss, esok hantar 10 carton Milo.', 'A customer sends a voice note: Boss, esok hantar 20 coil strap 12mm.'),
                  ('In your company: product photos and promo videos, without a studio.', 'At Mosca: machine photos and how-to videos, without a studio.'),
                  ('checks the stock in SQL Account, drafts the Sales Order', 'checks the stock in SuDu, drafts the Sales Order')]},
    'why-agent': {
        'text': [('Ali bin Osman: 2 grade C egg, 2 grade B egg', 'Pasir Gudang Carton: 2 RO-M Fusion, 20 coil strap 12mm'),
                 ('Open SQL Account, create a Sales Order, check the stock, then reply&hellip;', 'Open SuDu, create a Sales Order, check the stock, then reply&hellip;')],
        'notes_set': '"Why do we need an AI Agent at all? Look at a normal customer message: 2 RO-M Fusion machines and 20 coils of 12 mm strap. On the left, a chatbot tells our sales admin what to do: open SuDu, create the Sales Order, check the stock, reply to the customer. Helpful, but she still does all the typing. On the right, an AI Agent does the job: the Sales Order is drafted in SuDu, customer, items and prices filled in, waiting for 1 click. Why can’t the chatbot do it? It cannot click, it forgets, it does not know our rules, and nothing stops it. So we give the brain 4 things."\n\nNext: "So what exactly is an AI Agent?"'},
    'what-is-agent': {
        'text': [('Ali bin Osman: 2 grade C egg, 2 grade B egg', 'Pasir Gudang Carton: 2 RO-M Fusion, 20 coil strap 12mm'),
                 ('&ldquo;bwg besar 10kg x ---&rdquo; &rarr; big onions, 10 kg bags. Quantity missing, so it asks.', '&ldquo;seal head RO-M x ---&rdquo; &rarr; sealing head for the RO-M Fusion. Quantity missing, so it asks.'),
                 ('Check stock &rarr; 42 bags.', 'Check stock &rarr; 42 pieces.'),
                 ('Jaya Grocer&rsquo;s last price for big onions: RM28 a bag.', 'This customer&rsquo;s last price for 12 mm strap: RM96 a coil.')],
        'notes': [('bwg, bawang and onion are the same thing. Here it reads big onions, 10 kg bags, and sees the quantity is missing, so it asks.',
                   'seal head, sealing head and the part code are the same thing. Here it reads a sealing head for the RO-M Fusion, and sees the quantity is missing, so it asks.'),
                  ("Jaya Grocer's last price for big onions: RM28 a bag.", "This customer's last price for 12 mm strap: RM96 a coil."),
                  ('it has never seen your company.', 'it has never seen our company.'),
                  ('Next: "How do you turn the brain into a good staff member? The same way you set up a new hire."', 'Next: "So how do we set one up? Like a new hire."')]},
    'imagine': {
        'text': [('runs your whole company', 'runs Mosca&rsquo;s daily work'),
                 ('Orders, invoices, stock and payments, done by AI Agents.', 'Orders, POs, stock and payments at Mosca, done by AI Agents.'),
                 ('Physical AI: robots that pick, pack and build, next to your people.', 'Physical AI: robots that pick parts and help assemble machines, next to our team.'),
                 ('The company runs itself', 'Mosca runs itself'),
                 ('It has already started.', 'At Mosca, it has already started.')],
        'notes_set': '(Slow down. Let the room picture it.)\n\n"Imagine a day when AI runs Mosca’s daily work.\n\nToday, AI Agents can already run the office: take the orders, raise the POs, watch the stock and chase the payments, inside SuDu, with us approving.\n\nNext, AI walks onto the floor. Physical AI: robots that pick parts in the warehouse and help assemble machines, next to our team.\n\nAnd one day, the company runs itself. We set the goal. AI does the rest, and still asks us before the big decisions.\n\nSounds far away? At Mosca it has already started: our orders, stock and assembly already run on SuDu, so the AI has the hands it needs. Watch this."\n\nNext: the video, F.03 at BMW.'},
    'vision': {
        'text': [('SuDu AI is the AI ERP built for this, to serve businesses', 'SuDu AI is the AI ERP built for this, and Mosca already runs on it')],
        'notes': [('"Our vision at SuDu is to build', '"SuDu’s vision is to build'),
                  ('That is why SuDu is the AI ERP built for this, to serve businesses:', 'That is why SuDu is the AI ERP built for this, and it is the system Mosca already runs on:'),
                  ('We built the system itself for AI,', 'SuDu built the system itself for AI,'),
                  ('every point is a job in your company.', 'every point is a job in our company.'),
                  ('That is where we are going. Let me show you what it looks like today."', 'That is where SuDu is going, and we are already on it. Let me show you the map."')]},
    'the-map': {'text': [('1 AI ERP to run your company', '1 AI ERP to run Mosca')]},
    'five-stages': {'text': [('Your company?', 'Mosca?')]},
    'top-5-issues': {
        'text': [('The system says 40 cartons. The shelf has 12.', 'The system says 40 coils. The shelf has 12.')],
        'notes': [('The system says forty cartons, the shelf has twelve.', 'The system says forty coils, the shelf has twelve.'),
                  ('Put your hand up if you have at least three of these." (Pause.)', 'SuDu already fixed some of these for us. The AI Agents go after the rest."')]},
    'guess-the-order': {
        'text': [('Bawang Putih Kopek 1kg', 'PP Strap 9mm, coil'), ('Bawang Putih Kopek 500g', 'Edge protector'), ('Bawang Besar China 10kg', 'Strap buckle 12mm, box'),
                 ('China', 'Strap'), ('A heading? A brand? Where the goods come from?', 'A heading? Which strap?'),
                 ('Bwg besar', 'PP 12mm'), ('10kg x ---', 'white x ---'), ('Bawang besar. How many 10 kg bags?', '12 mm PP strap, white. How many coils?'),
                 ('Ayam cincang', 'Seal head'), ('8ekor x ---', 'RO-M x ---'), ('Minced chicken, 8 birds. How many?', 'Sealing head for the RO-M. How many?'),
                 ('25mm clear 1pc', '9mm blk 1pc'),
                 ('Seri Mewah Hypermarket Sdn Bhd', 'Pasir Gudang Carton Sdn Bhd'), ('Seri Mewah Hypermarket (Kepong Branch)', 'Pasir Gudang Carton (Plant 2)'),
                 ('Lot 12, Jalan Kepong Baru 3,', 'Lot 12, Jalan Tanjung 3,'), ('52100 Kepong, Kuala Lumpur', '81700 Pasir Gudang, Johor'), ('03-6250 0000', '07-250 0000'),
                 ('MJF01', 'MOS01'), ('Maju Jaya Foods Sdn Bhd', 'Mosca Malaysia Sdn Bhd'), ('Grocery', 'Packing'),
                 ('BAG (10)', 'COIL'), ('PKT (1)', 'PC'), ('BAG (1)', 'BOX'),
                 ('Goods must have at least 6 months shelf life.', 'Strap coils on pallets, max 1.2 m high.'),
                 ('Check the price and unit (BAG of 10?)', 'Check the price and unit (COIL or BOX?)'),
                 ('Key every line into SQL Account', 'Key every line into SuDu')],
        'notes_set': '"This is the kind of order our sales team gets every day. What exactly did this customer order?" (Pause.)\n\n(Next: the question marks appear.) "Strap: is that a heading? PP 12 mm white, times what? How many coils? Seal head for the RO-M, how many? 9 mm black, 1 piece: which item is that, which code? And deliver before twelve: which day?\n\nNobody outside our office could decode this. But someone inside does it, for every order: opens the chat, guesses, checks the last order, looks up the codes, and types it into SuDu."\n\n(Next: a PDF purchase order slides in.) "Some customers are neater and send a PDF PO. Better, but someone still matches their codes to ours, checks the price and the unit, a coil or a box, and keys every line into SuDu. Then the next PO." (The PO is a mock-up with made-up names.)\n\nThis slide has 2 extra Next presses: the questions, then the PDF.\nNext: "And that same order gets typed again."'},
    'typed-three-times': {
        'html': [('<img class="sql" src="../assets/sql-h.png" alt="SQL Account">', '<img class="sql" src="../assets/logo-dark.png" alt="SuDu AI">')],
        'text': [('BWG-CN-10', 'PP12-WH'), ('AYM-CC-8', 'SEAL-ROM'), ('TP-25', 'PP09-BK'), ('EKOR', 'PC'), ('>BAG<', '>COIL<'),
                 ('Keyed into SQL Account', 'Keyed into SuDu'), ('Bawang 10kg', 'PP 12mm'), ('20 bag', '20'),
                 ('Ayam cincang', 'Seal head'), ('8 ekor', '8'), ('Chiller', 'B4-01'), ('Tape 25mm', 'PP 9mm'),
                 ('Picking list into Excel', 'Checked again by hand')],
        'notes_set': '"Follow 1 order once it is decoded. It comes in by WhatsApp, PDF or a phone call. Then a person keys it into SuDu: new sales order, customer, then line by line: item code, quantity, unit, price. About 4 minutes an order. Then someone checks it again by hand before it goes to the warehouse. Another 2 minutes.\n\nAt 80 orders a day, that is 8 hours: 1 full-time person who only types. And every retyping is another chance for a wrong code or a coil keyed as a box.\n\nSuDu keeps our records right. The typing around it is still done by people. That is exactly the work the Sales AI takes over."\n\nNote: 80 orders, 4 and 2 minutes are an example, not Mosca’s measured figures. Replace them with ours if we have them.\nNext: "Problem two: the routine work."'},
    'problem-3': {
        'text': [('KEDAI AH SENG', 'A REGULAR CUSTOMER'), ('CARTONS ORDERED PER WEEK', 'COILS ORDERED PER WEEK')],
        'notes': [('Every week, nine or ten cartons.', 'Every week, nine or ten coils.'), ('Seven weeks later someone asks, whatever happened to Ah Seng?', 'Seven weeks later someone asks, whatever happened to that customer?')]},
    'problem-4': {
        'html': [('<img src="../assets/sql-h-white.png" alt="SQL Account">', '<img src="../assets/logo-white.png" alt="SuDu AI">')],
        'text': [('SQL ACCOUNT SAYS', 'THE SYSTEM SAYS'), ('>ctn<', '>pcs<'), ('New cartons go out first. The old ones sit at the back and expire.', 'New stock goes out first. The old stock sits at the back and ages.'),
                 ('10 pieces keyed as 10 cartons.', '10 pieces keyed as 10 boxes.'), ('Expired stock thrown out', 'Old stock written off')],
        'notes_set': '"Problem four: stock. The system says forty, the shelf has twelve. This is what happens in most warehouses, and why we put SuDu WMS in.\n\nPaper picking: the wrong item or quantity goes out and nobody updates the system. No fixed shelf spot, so nobody knows where things are. The oldest stock is not sent first. Pieces get keyed as boxes. And everything is typed in the next day.\n\nThe cost: we promise stock we don’t have, old stock gets written off, staff spend hours searching, and the warehouse stops for the count.\n\nWith SuDu WMS, every move is scanned, so our numbers can be trusted. That matters for AI: if we don’t trust the number, neither a person nor an AI can promise stock to a customer."\n\nNext: "And problem 5: cash."'},
    'ai-guru': {
        'text': [('SuDu gives it the hands: WMS and MES, on top of SQL Account.', 'At Mosca the hands are already in place: SuDu WMS and assembly, on top of SQL Account.')],
        'notes': [('That is what SuDu gives it. WMS for the warehouse: it scans, counts and picks your stock. MES for the factory: it tracks every job and every batch. All on top of SQL Account, where your orders, invoices and payments already live.',
                   'At Mosca, those hands are already in place: SuDu WMS for the warehouse, SuDu for MRP and assembly, all on top of SQL Account for finance.')]},
    'section-wms-mes': {
        'text': [('The warehouse and the factory: the 2 systems your AI Agent works in.', 'We already run them on SuDu. They are the hands our AI Agents will use.')],
        'notes_set': '"So what is underneath the AI? At Mosca, it is already there. SuDu runs our warehouse: receiving, putaway, picking, packing, delivery and counts. And SuDu runs our planning and assembly: MRP, material reservations, assembly jobs. These are the hands our AI Agents will use. A quick reminder of what each one does, starting with the warehouse."\n\nNext: "First, the warehouse in 5 steps."'},
    'warehouse-5': {
        'text': [('Milo 1kg', 'PP Strap 12mm'), ('Cooking Oil 5L', 'Sealing head, RO-M'), ('Sugar 2kg', 'PP Strap 9mm'),
                 ('Every carton has a label, batch and expiry.', 'Every coil and part has a label and batch.'),
                 ('Seal and quantity', 'Fit and quantity'), ('EXPIRY', 'SERIAL'), ('Mar 2027', 'SH-2411-07'),
                 ('Batch and expiry saved', 'Batch and serial saved'), ('Every carton now has its own label.', 'Every part now has its own label.'),
                 ('Every carton can be traced.', 'Every part can be traced.'), ('Put away &middot; 12 CTN', 'Put away &middot; 12 PCS'),
                 ('Scan the carton', 'Scan the item'), ('Scan each carton', 'Scan each item'),
                 ('Packed. The DO goes to SQL Account.', 'Packed. The DO is ready for the invoice.'),
                 ('Fewer returns, and less expired stock thrown away.', 'Fewer returns, and no old stock left at the back.'),
                 ('40 CTN', '40 PCS'), ('38 CTN', '38 PCS'), ('2 cartons missing', '2 pieces missing')],
        'notes_set': '"This is the warehouse side of SuDu, the system we already use. Every warehouse runs on 5 steps: receive, control, store, ship, count. Each step has 1 thing that must match, and SuDu WMS checks it with a scan.\n\nAs I go through them, think about this: every one of these steps is now recorded in SuDu, so an AI Agent can read it and act on it."\n\n(Next) Receive: "The truck arrives, we scan the PO and each item. Here, 2 coils of 9 mm strap are short, and it is flagged at the door. We only pay for what arrived."\n\n(Next) Control: "QC checks the fit and quantity, the label prints, and the batch and serial are saved. A customer complains? We know the batch and the supplier in seconds."\n\n(Next) Store: "Scan the item, SuDu picks the rack, scan the rack. Nobody hunts for stock."\n\n(Next) Ship: "The Sales Order becomes a pick list by rack, scanned as we pick, oldest first. Fewer returns."\n\n(Next) Count: "We count on the phone. The system says 40, we count 38, so the 2 missing pieces wait for approval before the adjustment posts to SQL Account. No full-day stop for the count."\n\nThis slide has 5 extra Next presses, 1 per step.\nNext: "This is what SuDu WMS does for us."'},
    'factory-5': {
        'text': [('Job JO-0412 &middot; Chilli Sauce', 'Job JO-0412 &middot; RO-M Fusion'), ('Mega Mart &middot; 2,000 btl', 'Pasir Gudang Carton &middot; 20 units'),
                 ('Chilli, bottles, caps', 'Frames, motors, sealing heads'), ('Line 2 &middot; Tue 8am', 'Assembly bay 2 &middot; Tue 8am'),
                 ('Chilli paste &middot; 400 kg', 'Sealing head &middot; 20'), ('Bottles &middot; 2,000', 'Drive motor &middot; 20'), ('Caps &middot; 50 more', 'Screws &middot; 200 more'),
                 ('Every kg is tied to job JO-0412.', 'Every part is tied to job JO-0412.'), ('Line 2 &middot; JO-0412', 'Bay 2 &middot; JO-0412'),
                 ('1,200 of 2,000', '12 of 20'), ('MACHINE', 'LABOUR'), ('3h 40m', '31 hours'), ('Machine time saved', 'Labour time saved'),
                 ('Weight, seal, label', 'Tension, seal, safety'), ('12 btl &middot; loose cap', '1 unit &middot; weak seal'), ('Scrapped', 'Rework'),
                 ('2411-L2 &middot; Nov 2027', '2411-01 to 20'), ('2411-L2', '2411-01 to 19'), ('BATCH', 'SERIALS'),
                 ('Scrap today: 0.6%.', '1 back to rework, 19 passed.'), ('Scrap recorded', 'Rework recorded'),
                 ('and you know your real scrap rate.', 'and you know how many pass first time.'),
                 ('1,988 bottles', '20 machines'), ('RM 0.82 per bottle', 'Per machine, from real parts'), ('New batch created', 'Serials created')],
        'notes_set': '"Now assembly. In SuDu we already plan with MRP and reserve materials for each assembly. The same 5 steps run every job: plan, issue the materials, assemble, QC, and finish."\n\n(Next) Plan: "A customer orders 20 RO-M Fusion. Before we say yes, SuDu checks frames, motors and sealing heads are in stock and books assembly bay 2 for Tuesday. We know we can deliver before we promise."\n\n(Next) Issue: "The BOM lists exactly what the job needs. The store picks and scans it out. Someone asks for 200 extra screws? That waits for approval."\n\n(Next) Assemble: "The job starts, output is logged on the phone, 12 of 20 so far, and labour time is recorded. We see every job live without walking the floor."\n\n(Next) QC: "Each machine is tested: tension, seal, safety. 1 unit has a weak seal and goes back for rework, and it is recorded."\n\n(Next) Finish: "20 machines go into stock with their serials, and SuDu works out the real cost per machine from the parts actually used. It posts to SQL Account."\n\nThis slide has 5 extra Next presses, 1 per step.\nNote: quantities and the job are an example, not a real Mosca job.\nNext: "Before I show the AI Agents, 3 questions you will probably ask."'},
    'faq': {
        'text': [('I already have SQL Account.<br>Why do I still need SuDu AI?', 'We already run SuDu ERP.<br>Why add the AI Agents?')],
        'notes_set': '"Before I show you the AI Agents, 3 questions you will probably ask.\n\nOne: we already run SuDu ERP, so why add the AI Agents? Two: why not just connect Claude or ChatGPT to our systems ourselves? Three: is our data safe?"\n\nNext: "Question 1."'},
    'why-sudu': {
        'text': [('I already have SQL Account.<br>Why do I still need SuDu AI?', 'We already run SuDu ERP.<br>Why add the AI Agents?'),
                 ('Because accounting is only the first layer of a company.', 'Because the ERP records the work. The AI Agents do it.'),
                 ('SQL Account tells you what <span class="sig" style="--sd:2.3s">already happened.</span> <span>SuDu runs what happens next.</span>',
                  'We already have the 3 layers. <span class="sig" style="--sd:2.3s">The AI Agents</span> <span>are the 4th.</span>')],
        'notes_set': '"(The question fills the screen. Let it sit.) We already run SuDu ERP. Why add the AI Agents?" (Next: the answer appears.) "Look at our company in layers.\n\nLayer 1 is accounting: SQL Account keeps our books. Layer 2 is the warehouse: SuDu WMS, every move scanned. Layer 3 is planning and assembly: MRP, reservations, assembly jobs in SuDu.\n\nWe already have those 3. They record the work, but people still do the work: typing orders, raising POs, chasing payments, checking stock, building reports.\n\nLayer 4 is the AI Agents. They read all 3 layers and do that work, and our people approve. That is the step I am asking us to take."\n\nNext: "Question 2: why not just connect Claude or ChatGPT ourselves?"'},
    'section-demo': {
        'html': [('<b>1</b> sample company &middot; ', 'Sample data &middot; ')]},
    'demo-day': {
        'text': [('The 6 AI Agents in today&rsquo;s demo', 'The 6 AI Agents we would hire'),
                 ('A sample food distributor that runs SQL Account, with SuDu AI connected. Each agent has one job.', 'Shown with sample data in Mosca&rsquo;s world: machines, spare parts and PP strap. Each agent has one job.')]},
    'uc-02': {
        'text': [('Create SO for Jaya Grocer: bawang besar 10kg x 6, ayam cincang 8 ekor x 4. Deliver tomorrow before 12pm.', 'Create SO for Jaya Grocer: strap buckles 12mm x 6 boxes, PP strap 12mm x 4 coils. Deliver tomorrow before 12pm.'),
                 ('Bawang Besar China 10kg', 'Strap buckle 12mm, box'), ('Ayam Cincang (8 ekor)', 'PP Strap 12mm, coil')]},
    'uc-whatsapp': {'text': [('Milo 1kg x 8 ctn, Maggi Ayam 5s x 6 ctn', 'PP strap 12mm x 8 coils, strap buckles 12mm x 6 boxes'),
                             ('Total RM2,988.00.', 'Total RM784.00.')]},
    'uc-email': {'text': [('Milo 1kg x 10 ctn, Maggi Kari 5s x 5 ctn', 'PP strap 12mm x 10 coils, strap buckles 12mm x 5 boxes'),
                          ('Milo 1kg', 'PP Strap 12mm, coil'), ('Maggi Kari 5s', 'Strap buckle 12mm, box'), ('10 ctn', '10 coils'), ('5 ctn', '5 boxes'),
                          ('285.00', '62.00'), ('2,850.00', '620.00'), ('118.00', '48.00'), ('590.00', '240.00'), ('RM3,440.00', 'RM860.00')]},
    'uc-03': {'html': [('<i>J</i><div>Jaya Grocer KL', '<i>P</i><div>Jaya Grocer KL')]},
    'uc-05': {
        'text': [('/accounting stock balance for Milo and Maggi', 'Stock balance for PP strap and RO-M sealing heads'),
                 ('Type /accounting to ask SQL Account directly', 'Ask in plain words'), ('Or ask the ERP, after it updates', 'It reads SuDu WMS, live'),
                 ('/accounting reads straight from SQL Account.', 'Answers straight from SuDu WMS.'), ('Source: SQL Account', 'Source: SuDu WMS'),
                 ('Milo 1kg', 'PP Strap 12mm'), ('Maggi Kari 5s', 'PP Strap 9mm'), ('Maggi Ayam 5s', 'Sealing head, RO-M'),
                 ('40 ctn', '40 coils'), ('85 ctn', '85 coils'), ('62 ctn', '62 pcs')],
        'notes_set': '"Inventory AI, use case 1 of 3: check the stock balance. Ask in plain words. It reads SuDu WMS, live. The answer comes back in seconds, with the minimum level next to it."\n\nNote: sample data; the screen is an illustration of SuDu AI.\nNext: "Inventory AI: create a stock report."'},
    'uc-06': {'html': [('<span>Milo</span>', '<span>PP12</span>'), ('<span>Kari</span>', '<span>PP9</span>'), ('<span>Ayam</span>', '<span>PP15</span>'),
                       ('<span>Rice</span>', '<span>Seal</span>'), ('<span>Oil</span>', '<span>Motor</span>'), ('<span>Sugar</span>', '<span>Arch</span>')]},
    'uc-08': {'text': [('Milo 1kg', 'Steel frame, RO-M'), ('160 ctn', '40 pcs'), ('Maggi Kari 5s', 'Guide arch'), ('40 ctn', '40 pcs')]},
    'uc-09': {'text': [('GoldenPalm-INV-8841.pdf', 'JPS-INV-8841.pdf')]},
    'uc-10': {'text': [('(Milo 1kg, 160 ctn)', '(steel frames, 40 pcs)')], 'html': [('<i>G</i><div>Golden Palm (supplier)', '<i>J</i><div>Golden Palm (supplier)')]},
    'uc-11': {'text': [('Mega Mart', 'Senai Logistics'), ('Sri Murni', 'Tebrau Paper')]},
    'uc-14': {'text': [('Kedai Ah Seng', 'Skudai Furniture'), ('Restoran Hijau', 'Mersing Sawmill'),
                       ('send them our November promo', 'send them our strap promo'), ('November-promo.pdf', 'Strap-promo.pdf')]},
    'meme-pool': {'notes_set': '(This one is for a laugh. Let it land.)\n\n"Be honest. The boss is busy playing with the new AI Agent. The admin preparing the report is drowning. And the admin keying in orders? Already at the bottom of the pool." (pause for the laugh)\n\n"That is exactly what I don’t want for our team. The AI Agents take the typing and the chasing, so our people work on customers and on the floor."\n\nNext: "So what does it take? AI is like a house."'},
    'the-house': {'notes': [('AI is like a house. Most people only look at the roof.', 'AI is like a house. Most people only look at the roof. The good news: at Mosca, most of the house is already built.')]},
    'you-stay-the-boss': {'notes': [('You just saw it do a lot.', 'You just saw what it can do.')]},
    'questions': {'notes': [('Take questions.', 'Take questions. Then propose the next step: a pilot with 1 or 2 agents, for example Sales AI and Purchase AI, on our own data.')]},
}
for _k, _v in MOSCA.items():
    _e = EDITS.setdefault(_k, {})
    for _f, _val in _v.items():
        if isinstance(_val, list):
            _e[_f] = _e.get(_f, []) + _val
        else:
            _e[_f] = _val


ENT = [('\u2019', '&rsquo;'), ('\u201c', '&ldquo;'), ('\u201d', '&rdquo;'), ('\u00b7', '&middot;'), ('\u2014', '&mdash;'), ('\u2013', '&ndash;')]


def _text(html, pairs, where):
    """Visible-text swaps: matches the text as typed or with HTML entities, replaces every copy, must match at least once."""
    for a, b in pairs:
        cands = [a, a.replace('&', '&amp;')]
        x = a
        for u, e in ENT:
            x = x.replace(u, e)
        cands += [x, x.replace('&amp;amp;', '&amp;')]
        hit = next((c for c in cands if c in html), None)
        assert hit, ('mosca: %s text not found' % where, a[:80])
        html = html.replace(hit, b)
    return html


def _swap(text, pairs, where):
    for a, b in pairs:
        assert text.count(a) == 1, ('mosca: %s swap matched %d times' % (where, text.count(a)), a[:80])
        text = text.replace(a, b)
    return text


# ---------------- Mosca demo: no setting-up part, no Up Sales AI, no demo note, no meme ----------------
DROP = {'demo-note', 'uc-01', 'intro-06', 'uc-14', 'meme-pool'}
PARTS = ['Sales', 'Inventory', 'Purchase', 'Collection', 'Finance']
_GONE = '(?:Setting up|Up Sales)'


def _rep(text, a, b, what):
    assert text.count(a) == 1, ('mosca: %s did not match once' % what, a)
    return text.replace(a, b)


def _demo_parts(k, html, css, notes):
    """5 AI Agents in 5 parts: drop Setting up and Up Sales from the demo pages."""
    if k == 'section-demo':
        html = _rep(html, '<b>6</b> AI Agents &middot; <b>7</b> parts', '<b>5</b> AI Agents &middot; <b>5</b> parts', k)
        html, c = re.subn(r'<div class="st u" style="--d:[^"]*"><i>\d</i><b>%s</b></div>' % _GONE, '', html)
        assert c == 2, k
        it = iter(range(1, 6))
        html = re.sub(r'(<div class="st u" style="--d:[^"]*"><i>)\d(</i>)', lambda m: m.group(1) + str(next(it)) + m.group(2), html)
        css = _rep(css, 'repeat(7, 220px)', 'repeat(5, 260px)', k)
        notes = _rep(notes, '6 AI Agents, 7 parts: setting up, then sales, inventory, purchase, collection, up sales and finance.',
                     '5 AI Agents, 5 parts: sales, inventory, purchase, collection and finance.', k)
        notes = _rep(notes, 'Next: "Before we start, 1 quick note about today\'s demo account."', 'Next: "First, meet the 5 AI Agents."', k)
    elif k == 'demo-day':
        html, c = re.subn(r'<div class="tm r" style="--d:[^"]*"><div class="ph"><img class="av" src="../assets/av/team-uma.svg" alt=""></div>.*?</p></div>', '', html, flags=re.S)
        assert c == 1, k
        html = _rep(html, 'The 6 AI Agents we would hire', 'The 5 AI Agents we would hire', k)
        css = _rep(css, 'repeat(6, 1fr)', 'repeat(5, 1fr)', k)
        notes = _rep(notes, 'the 6 AI Agents', 'the 5 AI Agents', k)
        notes = _rep(notes, ' Uma brings lost customers back.', '', k)
        notes = _rep(notes, 'First we set them up once, then each one does real jobs on the screen.', 'Each one does real jobs on the screen.', k)
        notes = _rep(notes, 'Next: "Before any agent works, we set it up once."', 'Next: the Sales AI intro slide.', k)
    elif k.startswith('intro-'):
        html, c = re.subn(r'<div class="[a-z]*"><i></i>%s</div>' % _GONE, '', html)
        assert c == 2, k
        m = re.search(r'Live demo &middot; Part (\d) of 7</div>\s*<h1[^>]*>([A-Za-z ]+?) AI', html)
        assert m, k
        p = PARTS.index(m.group(2)) + 1
        html = _rep(html, 'Part %s of 7' % m.group(1), 'Part %d of 5' % p, k)
        notes = _rep(notes, '"Part %s: ' % m.group(1), '"Part %d: ' % p, k)
    elif k == 'cover':   # the 'What is an AI Agent?' part is left out of this deck
        notes = _rep(notes, 'First, a quick look at what AI really is."', 'First, picture where this is going."', k)
    elif k == 'uc-13':
        notes = _rep(notes, 'Next: the Up Sales AI intro slide.', 'Next: the Finance AI intro slide.', k)
    elif k == 'uc-16':
        notes = _rep(notes, 'Next: "So that is the whole team at work. Now, be honest with me."',
                     'Next: "So that is the whole team at work. So what does it take? AI is like a house."', k)
    elif k == 'five-stages':
        html = _rep(html, '<span class="chip">Mosca?</span>', '<span class="chip">Our competitor</span>', k)
        css = _rep(css, '.mk.you .chip { background: #F2FBF7; color: var(--ink); } .mk.you .stm { background: #F2FBF7; }',
                   '.mk.you .chip { background: #FF4D4D; color: #fff; box-shadow: 0 0 30px rgba(255,77,77,.45); } .mk.you .stm { background: #FF4D4D; }', k)
        html = _rep(html, '<span class="chip">Your competitor</span>', '<span class="chip">Mosca</span>', k)
        # Mosca is the one moving ahead: its marker and the gap turn green, not warning orange
        css = _rep(css, '.mk.comp .chip { background: #FF8A5B; color: #1A0F0A; box-shadow: 0 0 40px rgba(255,138,91,.5); }',
                   '.mk.comp .chip { background: #00F5A9; color: #02221F; box-shadow: 0 0 40px rgba(0,245,169,.5); }', k)
        css = _rep(css, '.mk.comp .stm { background: #FF8A5B;', '.mk.comp .stm { background: #00F5A9;', k)
        css = _rep(css, 'border-top: 2.5px dashed #FF8A5B;', 'border-top: 2.5px dashed #00F5A9;', k)
        css = _rep(css, 'height: 16px; background: #FF8A5B; }', 'height: 16px; background: #00F5A9; }', k)
        css = css.replace('font-weight: 700; color: #FFB08F; }', 'font-weight: 700; color: #7DFFD0; }')
        notes = _rep(notes, '(Pause while the competitor marker climbs.) Here is the point. The future is not coming; it is here. Your competitor can already be at 4.0 while you are at 3.0, and in every revolution so far, the ones who moved first took the customers. The gap grows every year."',
                     '(Pause while the Mosca marker climbs.) Here is the point. The future is not coming; it is here. Our competitor stays at 3.0. With AI agents, Mosca moves to 4.0, and in every revolution so far, the ones who moved first took the customers. The gap grows every year."', k)
    return html, css, notes


def build_mosca(by, demo_keys, steps, page, raw_shell):
    """by: {slide key: slide dict} from build.py; demo_keys: the demo section keys in seminar order;
    steps: {slide key: extra Next presses}, as in the seminar deck."""
    out = os.path.join(HERE, OUT)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    order = [(sec, [k for k in (demo_keys if ks == 'DEMO' else ks) if k not in DROP]) for sec, ks in ORDER]
    manifest, n = [], 0
    for sec, ks in order:
        for k in ks:
            s = copy.deepcopy(by[k])
            e = EDITS.get(k, {})
            s['html'] = _swap(s['html'], e.get('html', []), k + ' html')
            s['html'] = _text(s['html'], e.get('text', []), k + ' text')
            for a_, b_ in DECK_TEXT:
                s['html'] = s['html'].replace(a_, b_)
            for pat, rep in e.get('html_re', []):
                s['html'], c = re.subn(pat, rep, s['html'], count=1, flags=re.S)
                assert c == 1, ('mosca: %s html_re did not match' % k, pat)
            s['css'] = _swap(s['css'], e.get('css', []), k + ' css')
            notes = _swap(s['notes'], e.get('notes', []), k + ' notes')
            if 'notes_set' in e:
                notes = e['notes_set']
            for a_, b_ in DECK_NOTES:
                notes = notes.replace(a_, b_)
            s['html'], s['css'], notes = _demo_parts(k, s['html'], s['css'], notes)
            n += 1
            name = '%02d-%s' % (n, k)
            with open(os.path.join(out, name + '.html'), 'w') as fh:
                fh.write(page(s['label'] + ' · SuDu AI for Mosca', sec, s['theme'], s['attrs'], s['css'], s['html']))
            item = {'file': '%s/%s.html' % (OUT, name), 'label': s['label'], 'section': sec, 'notes': notes}
            if k in steps:
                item['steps'] = steps[k]
            if os.path.exists(os.path.join(HERE, 'thumbs-mosca', name + '.jpg')):
                item['thumb'] = 'thumbs-mosca/%s.jpg' % name
            manifest.append(item)
    shell = raw_shell.replace('/*MANIFEST*/', json.dumps(manifest, ensure_ascii=False, indent=1))
    shell = shell.replace('Hire Your First AI Agent · click any slide', 'SuDu AI for Mosca · click any slide')
    assert 'SuDu AI for Mosca · click' in shell
    shell = re.sub(r'<title>[^<]*</title>', '<title>SuDu AI for Mosca</title>', shell, count=1)
    # no Mandarin version of this deck: the L key does nothing here
    shell = re.sub(r"if \(e\.key === 'l' \|\| e\.key === 'L'\) \{[^\n]*?return; \}", '', shell, count=1)
    with open(os.path.join(HERE, 'index-mosca.html'), 'w') as fh:
        fh.write(shell)
    print('mosca: %d slides' % len(manifest))
