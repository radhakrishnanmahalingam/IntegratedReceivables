# Builds the IR Suite 5.0 Receivables Workbook (Integrated Receivables, landscape A4) as HTML; Chrome prints it to PDF.
# Same layout and style as the OnBoarding Workbook (style.css / viewer.html / site.py are shared).
import glob, os, html, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
NAMED = {os.path.basename(p)[:-4]: 'img/' + os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'img', '*IR*.jpg'))}
FLOW = {os.path.basename(p)[:-4]: 'img/flow/' + os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'img', 'flow', 'IRF*.jpg'))}
e = html.escape
TITLE = 'The Receivables Workbook'

page_no = [0]
def foot(dark=False):
    page_no[0] += 1
    return f'<div class="foot{" on-dark" if dark else ""}">{page_no[0]} | {TITLE}</div>'

def flow_page(code):
    if not code or code not in FLOW: return None
    return f'<section class="page flowpg"><img src="{FLOW[code]}">{foot(True)}</section>'

def shot(code, caption):
    if code and code in NAMED:
        return f'<figure class="shot"><img src="{NAMED[code]}"><figcaption>{caption}</figcaption></figure>'
    return f'<figure class="shot missing"><div><i>Screenshot to follow</i><span>{caption}</span></div></figure>'

def chip(kind):
    return {'daily': '<span class="chip rec">Daily</span>', 'exc': '<span class="chip lbx">Exception</span>',
            'admin': '<span class="chip opt">Administrator</span>', 'sup': '<span class="chip opt">Supervisor</span>'}[kind]

def step_page(kicker, title, chips, menu, help_, how, tip, code, extra=None):
    lis = ''.join(f'<li>{h}</li>' for h in how)
    t = f'<div class="tip"><b>Tip</b>{tip}</div>' if tip else ''
    sub = f'<img class="sub-shot" src="{NAMED[extra]}">' if extra and extra in NAMED else ''
    return f'''<section class="page light step">
  <header><div class="kicker">{kicker}</div><h2>{e(title)}</h2><div class="chips">{chips}</div>
  <p class="help">{e(help_)}</p></header>
  <div class="body">{shot(code, 'Integrated Receivables › ' + menu)}
    <aside>{sub}<h4>How to</h4><ol>{lis}</ol>{t}</aside></div>
  {foot()}</section>'''

def opener(num, name, text, color, items):
    li = ''.join(f'<li><span>{n}</span>{e(t)}</li>' for n, t in items)
    return f'''<section class="page opener {color}">
  <div class="bignum">{num}</div>
  <div class="kicker gold">CHAPTER {num}</div>
  <h1 class="cond">{e(name)}</h1><div class="rule"></div>
  <p class="lead">{e(text)}</p>
  <ul class="steps">{li}</ul>
  {foot(True)}</section>'''

CHAPTERS = [
 ('01', 'Operate', 'Start the day: what is in flight, what needs a person, and who is paying.', 'dark'),
 ('02', 'Capture & Review', 'How payments and remittances arrive - scanned, as files and as e-mails - and what happens when they cannot be read.', 'blue'),
 ('03', 'Exceptions', 'The screens a transaction stops at when it cannot go straight through, in the order it meets them.', 'navy'),
 ('04', 'Post & Control', 'Send cash to the ERP, move batches, and watch the services that do the work.', 'dark'),
 ('05', 'Administration', 'Profiles, options, menus, users and backups - set once, used every day.', 'blue'),
]

# (no, chapter, title, shot, extra shot, flow, kind, menu path, help, how-to, tip)
S = [
 (1,'Operate','Dashboard','IR01_Dashboard',None,'IRF01_Dashboard_Flow','daily','Dashboard',
  'The first page after sign-in: the scorecard, today\'s straight-through rates and the receivables pipeline with its bottleneck.',
  ['Pick the view - <b>Operate</b>, <b>Monitor</b> or <b>Analyse</b> - and the scope (bank, company, stream).',
   'Read the <b>scorecard</b>: DSO, average days delinquent, past due, CEI, unapplied cash, touch-free rate.',
   '<b>Today</b> shows match hit rate, payment and remittance rates and items still in flight.',
   'The <b>pipeline</b> shows every stage from capture to extract with its count; the bottleneck is flagged. Click a stage to open its queue.'],
  'Transactions parked outside the flow show as a chip in the pipeline header - click it to release them in Batch Maintenance.'),
 (2,'Operate','My Transactions - the worklist','IR02b_Worklist_Active','IR02a_Worklist_Review','IRF02_Worklist_Flow','daily','Receivables Management › My Transactions',
  'Every transaction that needs a person, in three queues: Review (files and e-mails), Active (stopped at a step) and Unapplied cash.',
  ['Open <b>My Transactions</b>; set the scope (process date, bank, company, stream).',
   'Pick a queue: <b>Review</b>, <b>Active</b> or <b>Unapplied</b>.',
   'Each row shows where the transaction stopped (<b>Stuck at</b>), why (<b>Reason</b>) and how long it has waited.',
   'Click the reference to open it - the screen for that step opens with the item locked to you.'],
  'Right-click a lock or hold icon to release it (supervisor authority). Views and column layouts can be saved per user.'),
 (3,'Operate','Unapplied cash','IR02c_Worklist_Unapplied',None,None,'daily','My Transactions › Unapplied',
  'Payments and remittances not yet fully applied, per customer, with ageing.',
  ['Open the <b>Unapplied</b> queue.','Use the ageing chips and filters to find the oldest items.',
   'Use <b>Manual association</b> on a row to pair a remittance with its payment.','Open the row to apply it by hand.'],
  None),
 (4,'Operate','Payer Management','IR03_Payer_Management',None,'IRF03_Payer_Management_Flow','daily','Receivables Management › Payer Management',
  'Every payer the system can identify: contact, e-mail, address, stream, MICR accounts and e-mail senders.',
  ['The chips count <b>active</b>, <b>inactive</b>, <b>expiring</b> and <b>non-credit</b> payers.',
   'Search, then click a row to edit the payer.','<b>Add payer</b> creates one with its MICR accounts and e-mail senders.'],
  'Adding a MICR account or e-mail sender here means the next payment from it is identified automatically.'),
 (5,'Capture & Review','Scan Portal','IR04_Scan_Portal',None,'IRF04_Scan_Portal_Flow','daily','Receivables Management › Scan Portal',
  'Capture cheques and remittances from a desktop scanner.',
  ['Pick the <b>scanner</b>, transaction type, stream, bank and currency.','Press <b>Scan Now</b>.',
   'Every scanned batch is listed with its pages, transaction count and status as it moves on.'],
  None),
 (6,'Capture & Review','File Review','IR31_File_Review','IR31a_File_Queue','IRF16_File_Review_Flow','exc','My Transactions › Review › File',
  'Payment files that failed a check wait here. Open the file, correct the record and reprocess - or reject it.',
  ['Open <b>Review</b> and pick <b>File</b>; the <b>Reason</b> column says why each file stopped.',
   'Click the file name - it opens over the queue, locked to you.',
   'Correct the failing record in <b>Content</b>; the reason under the editor says what and where.',
   'Enter a <b>Comment</b>, then <b>Reprocess</b> or <b>Reject</b>. <b>Cancel</b> releases the lock.'],
  'When the source file is no longer on disk the file opens as a reject-only popup.'),
 (7,'Capture & Review','Email Review','IR36_Email_Review','IR36a_Email_Queue','IRF17_Email_Review_Flow','exc','My Transactions › Review › Email',
  'Remittance e-mails the system could not process on its own: no customer, amount missing, or more than one customer.',
  ['Open <b>Review</b> and pick <b>Email</b>.','Open the e-mail: header, body and every attachment, page by page.',
   'Fill in the <b>payer</b> and <b>amount</b>; check the payer record or add a rule.','<b>Post</b>, <b>hold</b> or <b>reject</b> - the reason is recorded on the e-mail.'],
  'A rule added here lets the next e-mail from the same sender go straight through.'),
 (8,'Exceptions','Data Perfection','IR30_Data_Perfection',None,'IRF14_Data_Perfection_Flow','exc','My Transactions › Active › Data Perfection',
  'Fix what the reader got wrong and identify the payer.',
  ['The header shows batch, unique number, item source and customer.','Check the <b>image</b> - zoom, rotate, page through.',
   '<b>Scan line correction</b>: routing, account and cheque number.','Search by MICR, customer or open AR to identify the payer, then <b>Accept</b>.'],
  None),
 (9,'Exceptions','IQUA Review','IR34_IQUA_Review',None,'IRF18_IQUA_Review_Flow','exc','My Transactions › Active › IQUA Review',
  'Image quality and usability: items whose image failed the checks stop here.',
  ['Open the item from the <b>Active</b> queue (stuck at IQUA Review).','The <b>cheque image</b> is shown with zoom, rotate and paging; <b>Image quality</b> shows the failed checks ticked - here skew, too light or dark and streaks.',
   '<b>Image usability</b> covers date, signature, payee, amounts and MICR.','<b>Accept</b> if the image is still usable, or <b>Reject</b> for a rescan.'],
  None),
 (10,'Exceptions','Duplicate Review','IR33_Duplicate_Review',None,'IRF19_Duplicate_Review_Flow','exc','My Transactions › Active › Duplicate review',
  'Duplicate detect checks every payment against earlier ones and holds a possible duplicate before it posts.',
  ['Open the item from the <b>Active</b> queue (stuck at Duplicate review).','<b>This transaction</b> - the new cheque - is on top.',
   '<b>Matched original</b> below: same cheque number, MICR line and amount, from an earlier batch.','<b>Accept</b> a genuine second payment; <b>Reject</b> stops the duplicate.'],
  'Reject needs the authority level set in the CoReject option.'),
 (11,'Exceptions','Manual Association','IR35_Manual_Association',None,'IRF20_Manual_Association_Flow','exc','My Transactions › Unapplied › Manual association',
  'Pair a remittance that arrived without its payment with the payment that pays it.',
  ['Use <b>Manual association</b> on an Unapplied row.','Tick the remittance in <b>Remit details</b>; its image shows alongside.',
   '<b>Payment details</b> lists the unapplied payments of the same customer - pick the one that pays it.',
   'Check the totals - <b>Difference 0.00</b> - then <b>Associate</b>.'],
  '<b>Continue Without Association</b> moves the remittance on without a payment.'),
 (12,'Exceptions','Remittance Correction','IR32_Remittance_Correction',None,'IRF15_Remittance_Correction_Flow','exc','My Transactions › Active › Remittance Correction',
  'Correct remittance lines against the image - click a line and see it on the document.',
  ['The remittance image shows the line being worked highlighted.','Each invoice line shows remit amount, invoice amount, difference and match status.',
   'Fix invoice numbers and amounts until payment and remittance balance - or take up the difference with an <b>adjustment code</b>.','<b>Validate</b> and <b>Accept</b>.'],
  None),
 (13,'Post & Control','Post to ERP','IR06_Post_to_ERP',None,'IRF05_Post_to_ERP_Flow','sup','Receivables Management › Post to ERP',
  'Send cash postings to the customer\'s ERP and see what was posted, what failed and why.',
  ['The totals show batches, not sent, posted, failed and the amount still to send.','Pick the <b>connector</b> and posting type (set up in OnBoarding).',
   'A failed posting shows the message returned by the ERP.','Select batches and post or re-post them.'],
  None),
 (14,'Post & Control','Batch Maintenance','IR09_Batch_Maintenance',None,'IRF06_Batch_Maintenance_Flow','sup','Admin › Batch Maintenance',
  'Change, release, reject or view batches from one screen. Every change is audited.',
  ['Pick <b>Change</b>, <b>Release</b>, <b>Reject</b> or <b>View</b>.','The counts show batches in the list, held, at extract and selected.',
   'Each batch shows its current and previous step; move it to another step.','The move queues the batch for the stager of that step.'],
  'The worklist date scope is saved per user; keep it within 62 days.'),
 (15,'Post & Control','Status Monitor','XIR11_Status_Monitor_Open_Invoices',None,'IRF07_Status_Monitor_Flow','sup','Monitors › Status Monitor',
  'Where every batch is in the process flow, and the open invoices behind it.',
  ['Pick the scope and date.','Follow the batch through the process flow.','Drill into the batch list and open invoices.'],
  None),
 (16,'Post & Control','Service Monitor','XIR12_Service_Monitor','XIR13_Stager_Service_Controller','IRF08_Service_Monitoring_Flow','admin','Monitors › Service Monitor',
  'The stagers and services that do the work: running, stopped, last activity.',
  ['Check every stager is <b>running</b>.','Use <b>Stager Service Controller</b> to start or stop a stager.','Look at the last activity when a queue stops moving.'],
  None),
 (17,'Administration','Remittance Data Profile','IR10_Remittance_Data_Profile',None,'IRF09_Remittance_Data_Profile_Flow','admin','Admin › Remittance Data Profile',
  'What each bank, company, site and stream captures: fields, entry layout, extraction, e-mail templates.',
  ['Set the scope: <b>Bank, Company, Site, Stream</b> (all = global profile).','Use the tabs: Fields, Entry Layout, Document Extraction, Email, Preview, Validate.',
   'Each field maps a label to its alias and database column.','<b>Save fields</b>.'],
  'Global fields are what every scope falls back to.'),
 (18,'Administration','Configuration','IR11_Configuration','XIR16_Configuration_Options','IRF10_Configuration_Flow','admin','Admin › Configuration',
  'IR options per bank, company and stream.',
  ['Pick the scope.','Find the option by name or key.','Edit the value and save; the change is audited.'],
  None),
 (19,'Administration','Menu and DB Configuration','XIR17_Menu_Configuration','XIR18_DB_Configuration','IRF11_Menu_and_DB_Configuration_Flow','admin','Admin › Menu Configuration · DB Configuration',
  'Which menus each module shows, and which database each function uses.',
  ['<b>Menu Configuration</b>: order and visibility of menu items.','<b>DB Configuration</b>: database connections per function.'],
  None),
 (20,'Administration','User Management','IR12_User_Management',None,'IRF12_User_Management_Flow','admin','Admin › User Management',
  'Users, their authority group, lock state and the modules they can use.',
  ['Find users by environment, authority group, bank or customer.','Open a user to change authority, unlock or reset.','Authority groups decide which screens and actions a user has.'],
  None),
 (21,'Administration','Batch Backup','XIR21_Batch_Backup',None,'IRF13_Batch_Backup_Flow','admin','Admin › Batch Backup',
  'Back up and restore batch data.',
  ['Pick the batches or date range.','Run the backup; restore from the list when needed.'],
  None),
]

GLOSSARY = [
 ('Batch','A group of transactions from one capture. Its batch value is the step it is at.'),
 ('Transaction','A payment, a remittance, or both, for one payer.'),
 ('Worklist queues','Review (files and e-mails), Active (stopped at a step), Unapplied (cash not yet applied).'),
 ('Data Perfection','Scan line correction and payer identification.'),
 ('IQUA','Image Quality and Usability Assessment of the item image.'),
 ('Duplicate detect','Automatic check of every payment against earlier ones (cheque number, MICR, amount).'),
 ('Manual Association','Pairing a remittance-only transaction with its payment.'),
 ('Remittance Correction','Correcting remittance lines until payment and remittance balance.'),
 ('MICR','The encoded line on a cheque: routing, account and cheque number.'),
 ('Touch-free','A transaction that went from capture to extract with no person involved.'),
 ('Unapplied cash','Payment not yet applied to open invoices.'),
 ('Post to ERP','Sending cash postings to the customer\'s ERP through a connector.'),
 ('Stager','A background IR service that processes batches at one step.'),
 ('DSO / CEI','Days Sales Outstanding / Collection Effectiveness Index.'),
]

P = []
P.append(f'''<section class="page cover">
  <div class="cv-left">
    <div class="the">The</div><div class="mast">Receivables</div>
    <div class="sub">Workbook &nbsp;·&nbsp; IR Suite 5.0</div>
    <div class="inissue"><span>IN THIS WORKBOOK</span></div>
    <div class="kick">INTEGRATED RECEIVABLES</div>
    <div class="headline">21 screens from capture to ERP posting</div>
    <p class="dek">Every Integrated Receivables screen, in the order a payment meets it.</p>
    <div class="two">
      <div><div class="kick">02 — CAPTURE &amp; REVIEW</div><b>Scan, files, e-mails</b><p>How payments arrive and what stops them.</p></div>
      <div><div class="kick">03 — EXCEPTIONS</div><b>Perfection to correction</b><p>Six screens for what cannot go straight through.</p></div>
    </div>
    <div class="cv-foot"><img src="img/logo_dark.png"><span>NOV 2026</span></div>
  </div>
  <div class="cv-right"><img src="img/cover_tilt.png"></div>
</section>''')
page_no[0] += 1

P.append(f'''<section class="page dark welcome">
  <div class="col">
    <div class="kicker">From the <b class="g">Product Desk</b></div>
    <h2 class="w">Every payment, one path</h2>
    <p>Integrated Receivables takes a payment from the moment it arrives - a scanned cheque, a bank file, a remittance e-mail -
    through identification, matching and correction, to the posting in the customer's ERP.</p>
    <p>Most transactions go straight through. The ones that do not stop at a step and land in <b>My Transactions</b>,
    the worklist, with the reason they stopped. This workbook follows the same path, one page per screen, each with its
    annotated flow, so you can train a new operator or look up a screen you rarely use.</p>
    <p>Pages marked <b class="g">Daily</b> are used every day, <b class="g">Exception</b> pages are where a transaction stops,
    and <b class="g">Supervisor</b> / <b class="g">Administrator</b> pages need that authority.</p>
  </div>
  <div class="col">
    <div class="kicker">How to use this workbook</div>
    <div class="legend">
      <div><span class="chip rec">Daily</span><p>Used every day by operators.</p></div>
      <div><span class="chip lbx">Exception</span><p>Where a transaction stops for a person.</p></div>
      <div><span class="chip opt">Supervisor</span><p>Posting, batch control, monitoring.</p></div>
      <div><span class="chip opt">Administrator</span><p>Set once, used every day.</p></div>
    </div>
    <div class="kicker" style="margin-top:9mm">Chapters</div>
    <ol class="mini"><li><span>★</span>Feature: AI Assist</li>{''.join(f'<li><span>{n}</span>{e(t)}</li>' for n,t,_,_ in CHAPTERS)}
      <li><span>&nbsp;</span>Daily checklist · Glossary · Notes</li></ol>
  </div>
  {foot(True)}</section>''')

cols = ''
for n, name, txt, _ in CHAPTERS:
    rows = ''.join(f'<li><span>{s[0]}</span>{e(s[2])}</li>' for s in S if s[1] == name)
    cols += f'<div class="stage"><div class="sn">{n}</div><h5>{e(name)}</h5><ul>{rows}</ul></div>'
P.append(f'''<section class="page light glance">
  <div class="kicker">THE PAYMENT PATH</div><h2>21 screens at a glance</h2>
  <p class="help">Capture, review, exceptions, posting - and the administration behind them.</p>
  <div class="grid">{cols}</div>{foot()}</section>''')

P.append(f'''<section class="page dark feature">
  <div class="fcol">
    <div class="kicker gold">FEATURE · AI ASSIST</div>
    <h1 class="cond fh">Ask what<br><span class="g">to work on.</span></h1>
    <p class="lead2">The search box in the footer of every IR screen is an operations assistant. Ask in plain language -
    what to work on first, why cash is unapplied, which batches are stuck - and it answers from your own data.</p>
    <div class="kicker" style="margin-top:7mm">What it knows</div>
    <ul class="dots">
      <li>The <b>worklist</b> - queues, counts, ageing and reasons.</li>
      <li><b>Unapplied cash</b> per customer and its age.</li>
      <li>The <b>pipeline</b> - where batches are and where they wait.</li>
      <li>The screen you are on, and how to get to the right one.</li>
    </ul>
  </div>
  <div class="fcol">
    <div class="kicker">How it works</div>
    <div class="cards">
      <div><b>Read-only</b>It looks things up; it never changes a transaction.</div>
      <div><b>Your scope</b>Answers use the bank, company and stream you are allowed to see.</div>
      <div><b>Links</b>Screen names in an answer open that screen.</div>
      <div><b>Billed</b>Tokens are billed as IR AI Assist on Usage &amp; Billing.</div>
    </div>
    <div class="promise"><b>Press Ctrl + K</b> on any IR screen to ask.</div>
  </div>
  {foot(True)}</section>''')
P.append(step_page('FEATURE · AI ASSIST', 'Using AI Assist', '<span class="chip rec">Every screen</span>', 'footer › Ask AI Assist',
    'Ask what to work on, why something is stuck, or where unapplied cash sits - and jump to the screen to fix it.',
    ['Click <b>Ask AI Assist</b> in the footer, or press <b>Ctrl + K</b>.','Ask, for example: <i>"What should I work on first?"</i> or <i>"Why is cash unapplied for this customer?"</i>',
     'Follow a screen link in the answer to go there.'],
    'AI Assist uses the Azure OpenAI key set on OnBoarding › Key Vaults.', 'XIR22_AI_Assist_What_To_Work_On', 'XIR23_AI_Assist_Unapplied_Cash'))
fp = flow_page('IRF_AI_Assist_Flow')
if fp: P.append(fp)

# extra "tools" pages after a screen: (title, menu suffix, help, how-to, tip, shot, extra shot)
MORE = {12: [
 ('The line menu', 'right-click a line',
  'Right-click any invoice line for the line functions - every one also has a keyboard shortcut.',
  ['<b>Insert</b> a line at the end (Ctrl+I), above (Ctrl+U) or below (Ctrl+D), or paste lines from the clipboard (Ctrl+Insert) - e.g. from a spreadsheet.',
   '<b>Delete</b> a line (Ctrl+Delete) or all lines (Ctrl+Shift+Delete). <b>Edit</b>: select all (Ctrl+A), <b>Move</b> lines to another transaction (Ctrl+M), edit (Ctrl+E).',
   '<b>Find Unmatched</b> (Alt+F) jumps to the next line that is not matched; <b>Add Customer as Secondary</b> (Ctrl+S) links the invoice\'s customer to the payer.',
   '<b>Unassociate</b> (Ctrl+Shift+U) splits a remittance from its payment; <b>Toggle Image</b> (Ctrl+F8) shows or hides the image.',
   '<b>Recognize Table</b> (Ctrl+X) reads the table on the image into lines; <b>Recognize All Tables</b> (Ctrl+Shift+X) does every page.'],
  'Image tools on the left: zoom (Alt+Up / Down), rotate (Alt+Left / Right), flip (Ctrl+F), save (Ctrl+S); Page Up / Down moves between pages.',
  'IR32c_RC_Menu_Insert', None),
 ('AR Lookup', 'AR Lookup (Alt+L)',
  "Search the customer's open receivables and apply invoices to the selected line - without leaving the screen.",
  ['Right-click a line › <b>AR Lookup</b>, or press <b>Alt+L</b>. The payer and the <b>remit amount to apply</b> are filled in.',
   'Search by <b>invoice number</b>, <b>remit amount</b>, <b>WB#</b> or customer; or use a quick search: no amount, exact amount, closed, invoice only, WB only, customer only, <b>predict</b>, different customer.',
   'Filter the loaded results; tick the invoices that the line pays.',
   'Check <b>target, selected, applied</b> and the <b>variance</b> (short / over), then <b>Apply</b>.'],
  'History shows the searches already run on this transaction.',
  'IR32e_RC_AR_Lookup', None),
 ('Balancing with adjustment codes', 'FCIND column',
  'When payment and remittance differ, an adjustment code on a line takes up the difference - with a reason, a status and a posting.',
  ['<b>Short or over pay</b>: enter the difference on a spare line (e.g. <b>-125.00</b>), then type the code in <b>FCIND</b> - <b>SP</b> sets FORCE BALANCE, fills in the system invoice number (777777777) and the note.',
   '<b>Deductions</b>: split the difference into lines with take-back codes such as <b>DISC</b> (discount) or <b>FRT</b> (freight); each line keeps its own reason.',
   'A negative <b>Amt to Adj</b> on an invoice line opens FCIND at once - no adjustment without a code.',
   'A code must match the sign of the amount, and can require a field - FRT asks for the freight bill number in <b>Notes</b>.'],
  'Codes are set up per work type (code, sign, status, system invoice number, note, required field). The difference must reach 0.00 before Accept.',
  'IR32k_RC_Deductions', 'IR32i_RC_SP_Balanced'),
 ('Actions, balancing and audit history', 'toolbar',
  'The toolbar under the grid acts on the whole transaction; the totals tell you when it can go on.',
  ['<b>Send Email</b> (Alt+S) or <b>SMS</b> (Alt+W) to the customer; <b>Attachments</b> (Alt+U), <b>Notes</b> (Alt+N) and <b>Alerts</b> (Alt+T) stay with the transaction.',
   '<b>Hold</b> (Alt+H), <b>Change Priority</b> (Alt+P), <b>Reject</b> (Alt+R) or <b>Escalate</b> (Alt+E) the item; <b>View Customer</b> (Alt+C) opens the payer.',
   '<b>Header Amount Editor</b> (Alt+M) corrects the payment / remittance header amounts; <b>Audit History</b> lists every event, oldest first.',
   'Payment amount, remit amount and <b>difference</b> are always shown: <b>Save</b> keeps your work, <b>Validate</b> (Ctrl+F10) checks the lines, <b>Accept</b> (F10) sends it on, <b>Cancel</b> (Ctrl+C) releases it.'],
  'Accept is only possible when the difference is zero and every line validates.',
  'IR32f_RC_Audit_History', 'IR32_Remittance_Correction'),
]}
MORE_FLOW = {12: 'IRF21_Remittance_Correction_Tools_Flow'}

for n, name, txt, color in CHAPTERS:
    steps = [s for s in S if s[1] == name]
    P.append(opener(n, name, txt, color, [(s[0], s[2]) for s in steps]))
    for s in steps:
        no, ch_, title, code, extra, flow, kind, menu, hlp, how, tip = s
        P.append(step_page(f'SCREEN {no} OF 21 · {ch_.upper()}', title, chip(kind), menu, hlp, how, tip, code, extra))
        fp = flow_page(flow)
        if fp: P.append(fp)
        for pg in MORE.get(no, []):
            P.append(step_page(f'SCREEN {no} · {title.upper()} TOOLS', pg[0], chip(kind), menu + ' › ' + pg[1], pg[2], pg[3], pg[4], pg[5], pg[6]))
        if no in MORE_FLOW:
            fp = flow_page(MORE_FLOW[no])
            if fp: P.append(fp)

P.append(step_page('EVERY SCREEN', 'Export any grid', '<span class="chip rec">Every grid</span>', 'any grid › Export',
    'Every modern IR grid exports to Excel, CSV, Word, PDF or the clipboard.',
    ['Press <b>Export</b> above the grid.','Pick Excel, CSV, Word, PDF or Copy.','The export uses the filters and columns you see.'],
    None, 'XIR24_Export_Excel_CSV_Word_PDF'))

DAILY = [('Start of day','Dashboard: scorecard, today, pipeline bottleneck'),('Start of day','Service Monitor: every stager running'),
 ('Review','File Review queue empty or worked'),('Review','Email Review queue empty or worked'),
 ('Active','Data Perfection items identified'),('Active','IQUA Review items accepted or rejected'),('Active','Duplicate Review items decided'),
 ('Active','Remittance Correction items balanced'),('Unapplied','Manual Association - remittances paired'),('Unapplied','Unapplied cash older than 2 days followed up'),
 ('End of day','Post to ERP: nothing failed, nothing left unsent'),('End of day','Batch Maintenance: no batch parked outside the flow')]
rows = ''.join(f'<tr><td>{i}</td><td>{e(a)}</td><td><b>{e(b)}</b></td><td class="c"><span class="box"></span></td><td></td><td></td></tr>' for i, (a, b) in enumerate(DAILY, 1))
P.append(f'''<section class="page light checklist">
  <div class="kicker">WORKBOOK · DAILY CHECKLIST</div><h2>Operator day</h2>
  <div class="meta"><div>Date <span class="line"></span></div><div>Stream <span class="line"></span></div><div>Operator <span class="line"></span></div></div>
  <table><thead><tr><th>#</th><th>When</th><th>Check</th><th>Done</th><th>Time</th><th>Initials</th></tr></thead>
  <tbody>{rows}</tbody></table>{foot()}</section>''')

g = ''.join(f'<div class="term"><b>{e(a)}</b><p>{e(b)}</p></div>' for a, b in GLOSSARY)
P.append(f'''<section class="page light glossary"><div class="kicker">WORKBOOK · REFERENCE</div><h2>Glossary</h2>
  <div class="terms">{g}</div>{foot()}</section>''')
P.append(f'''<section class="page light notes"><div class="kicker">WORKBOOK</div><h2>Notes</h2>
  <div class="lines">{'<div></div>' * 18}</div>{foot()}</section>''')
P.append(f'''<section class="page cover back">
  <div class="bk"><div class="the">The</div><div class="mast sm">Receivables</div>
  <h3>Thank you for working with IR Suite 5.0.</h3>
  <p>Questions about a screen? Ask AI Assist (Ctrl + K on every IR screen) or contact your IR Suite product team.</p>
  <img src="img/logo_white.png"></div></section>''')

CSS = open(os.path.join(HERE, 'style.css'), encoding='utf-8').read()
doc = f'''<!doctype html><html><head><meta charset="utf-8"><title>Receivables Workbook</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800&family=Oswald:wght@500;600;700&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>{''.join(P)}</body></html>'''
open(os.path.join(HERE, 'workbook.html'), 'w', encoding='utf-8').write(doc)
open(os.path.join(HERE, 'sections.html'), 'w', encoding='utf-8').write('\n'.join(P))
toc = []
for i, p in enumerate(P, 1):
    m = re.search(r'<h1 class="cond">(.*?)</h1>', p)
    k = re.search(r'<div class="kicker[^"]*">(.*?)</div>\s*(?:<h2[^>]*>(.*?)</h2>)?', p)
    if 'class="page cover"' in p and i == 1: toc.append({'t': 'Cover', 'p': i, 'l': 0})
    elif m and re.search(r'CHAPTER (\d+)', p): toc.append({'t': html.unescape(re.search(r'CHAPTER (\d+)', p).group(1) + ' · ' + m.group(1)), 'p': i, 'l': 0})
    elif 'page dark feature' in p: toc.append({'t': 'Feature · AI Assist', 'p': i, 'l': 0})
    elif k and k.group(2): toc.append({'t': html.unescape(re.sub('<[^>]+>', '', k.group(2))), 'p': i, 'l': 1})
    elif 'cover back' in p: toc.append({'t': 'Back cover', 'p': i, 'l': 0})
json.dump(toc, open(os.path.join(HERE, 'toc.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('pages', len(P), 'toc', len(toc))
